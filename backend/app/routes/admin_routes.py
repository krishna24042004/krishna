from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required

from app import db
from app.models.scan import Scan
from app.models.user import User


admin_bp = Blueprint("admin", __name__)


def require_admin():
    claims = get_jwt()
    if claims.get("role") != "admin":
        return False
    user = db.session.get(User, int(get_jwt_identity()))
    return bool(user and user.is_active and user.role == "admin")


@admin_bp.get("/admin/stats")
@jwt_required()
def admin_stats():
    if not require_admin():
        return jsonify({"error": "Forbidden", "message": "Administrator access required."}), 403
    return jsonify({
        "total_users": User.query.count(),
        "total_scans": Scan.query.count(),
        "safe_scans": Scan.query.filter_by(classification="safe").count(),
        "suspicious_scans": Scan.query.filter_by(classification="suspicious").count(),
        "phishing_scans": Scan.query.filter_by(classification="phishing").count(),
    })


@admin_bp.get("/admin/users")
@jwt_required()
def admin_users():
    if not require_admin():
        return jsonify({"error": "Forbidden", "message": "Administrator access required."}), 403
    users = User.query.order_by(User.created_at.desc()).limit(200).all()
    return jsonify({
        "users": [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role,
                "is_active": user.is_active,
                "created_at": user.created_at.isoformat(),
            }
            for user in users
        ]
    })


@admin_bp.get("/admin/scans")
@jwt_required()
def admin_scans():
    if not require_admin():
        return jsonify({"error": "Forbidden", "message": "Administrator access required."}), 403
    scans = Scan.query.order_by(Scan.created_at.desc()).limit(200).all()
    return jsonify({
        "scans": [
            {
                "scan_id": scan.id,
                "user_id": scan.user_id,
                "url": scan.submitted_url,
                "classification": scan.classification,
                "risk_score": scan.risk_score,
                "created_at": scan.created_at.isoformat(),
            }
            for scan in scans
        ]
    })
