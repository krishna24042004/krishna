from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app import db
from app.models.user import User
from app.services.qr_service import MAX_QR_IMAGE_BYTES, QRImageError, extract_qr_url
from app.services.scan_service import scan_and_persist_url
from app.utils.validators import URLValidationError


qr_bp = Blueprint("qr", __name__)


@qr_bp.post("/qr/scan")
@jwt_required()
def scan_qr():
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return jsonify({"error": "Validation Error", "message": "Choose a QR image to upload."}), 400

    image_bytes = uploaded.stream.read(MAX_QR_IMAGE_BYTES + 1)
    if len(image_bytes) > MAX_QR_IMAGE_BYTES:
        return jsonify({"error": "File Too Large", "message": "Image must not exceed 5 MB."}), 413

    try:
        extracted_url = extract_qr_url(image_bytes)
        user = db.session.get(User, int(get_jwt_identity()))
        if not user:
            return jsonify({"error": "Unauthorized", "message": "Account not found."}), 401
        scan_result = scan_and_persist_url(extracted_url, user)
    except QRImageError as error:
        return jsonify({"error": "Invalid QR Image", "message": str(error)}), 400
    except URLValidationError as error:
        return jsonify({
            "error": "Invalid QR URL",
            "message": f"The QR code contains text that cannot be scanned as a supported web URL: {error}",
        }), 400

    current_app.logger.info("QR URL extracted and scanned for user_id=%s", user.id)
    return jsonify({
        "extracted_url": extracted_url,
        "scan": scan_result,
        "opened_url": False,
    }), 201
