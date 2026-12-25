from flask import Blueprint, jsonify, request

from app.services.feature_service import analyze_url_features
from app.utils.validators import URLValidationError


feature_bp = Blueprint("features", __name__)


@feature_bp.post("/features/extract")
def extract_features():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid Request", "message": "A JSON object is required."}), 400

    url = payload.get("url")
    try:
        result = analyze_url_features(url)
    except URLValidationError as error:
        return jsonify({"error": "Invalid URL", "message": str(error)}), 400

    return jsonify(result)
