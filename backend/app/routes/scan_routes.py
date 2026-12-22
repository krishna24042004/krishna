from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app import db
from app.models.user import User
from app.models.scan import Scan
from app.services.scan_service import scan_and_persist_url
from app.utils.validators import URLValidationError


scan_bp = Blueprint("scan", __name__)


@scan_bp.post("/scan")
@jwt_required()
def scan_url():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid Request", "message": "A JSON object is required."}), 400

    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "Unauthorized", "message": "Account not found."}), 401

    try:
        result = scan_and_persist_url(payload.get("url"), user)
    except URLValidationError as error:
        return jsonify({"error": "Invalid URL", "message": str(error)}), 400

    return jsonify(result), 201


@scan_bp.get("/scan/<int:scan_id>")
@jwt_required()
def scan_detail(scan_id):
    user_id = int(get_jwt_identity())
    scan = db.session.get(Scan, scan_id)
    if not scan or scan.user_id != user_id:
        return jsonify({"error": "Not Found", "message": "Scan not found."}), 404

    features = {}
    for feature in scan.features:
        features[feature.feature_name] = (
            feature.feature_text if feature.feature_text is not None
            else float(feature.feature_value) if feature.feature_value is not None
            else None
        )

    explanations = [
        {
            "feature_name": item.feature_name,
            "contribution": float(item.contribution),
            "direction": item.direction,
            "explanation": item.explanation,
        }
        for item in scan.explanations
    ]
    return jsonify({
        "scan_id": scan.id,
        "url": scan.submitted_url,
        "normalized_url": scan.normalized_url,
        "classification": scan.classification,
        "risk_score": scan.risk_score,
        "model_confidence": float(scan.model_confidence),
        "status": scan.status,
        "features": features,
        "explanations": explanations,
        "created_at": scan.created_at.isoformat(),
    })


@scan_bp.get("/scan/history")
@jwt_required()
def scan_history():
    user_id = int(get_jwt_identity())
    classification = request.args.get("classification")
    query = Scan.query.filter_by(user_id=user_id)
    if classification:
        query = query.filter_by(classification=classification)

    scans = query.order_by(Scan.created_at.desc(), Scan.id.desc()).all()
    return jsonify({
        "scans": [
            {
                "scan_id": scan.id,
                "url": scan.submitted_url,
                "classification": scan.classification,
                "risk_score": scan.risk_score,
                "status": scan.status,
                "created_at": scan.created_at.isoformat(),
            }
            for scan in scans
        ]
    })
