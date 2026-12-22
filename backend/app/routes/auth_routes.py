from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from app import db
from app.models.user import User
from app.utils.security import hash_password, validate_email, verify_password


auth_bp = Blueprint("auth", __name__)


def public_user(user: User) -> dict:
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "theme_preference": user.theme_preference,
        "notifications_enabled": user.notifications_enabled,
    }


@auth_bp.post("/auth/register")
def register():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid Request", "message": "A JSON object is required."}), 400

    name = str(payload.get("name", "")).strip()
    if not name or len(name) > 100:
        return jsonify({"error": "Validation Error", "message": "Name must contain 1 to 100 characters."}), 400

    try:
        email = validate_email(payload.get("email"))
        password_hash = hash_password(payload.get("password"))
    except ValueError as error:
        return jsonify({"error": "Validation Error", "message": str(error)}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Conflict", "message": "An account already exists for this email."}), 409

    user = User(name=name, email=email, password_hash=password_hash, role="user")
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": public_user(user)}), 201


@auth_bp.post("/auth/login")
def login():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid Request", "message": "A JSON object is required."}), 400

    try:
        email = validate_email(payload.get("email"))
    except ValueError as error:
        return jsonify({"error": "Validation Error", "message": str(error)}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not user.is_active or not verify_password(user.password_hash, payload.get("password", "")):
        return jsonify({"error": "Unauthorized", "message": "Email or password is incorrect."}), 401

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": public_user(user)})


@auth_bp.get("/auth/profile")
@jwt_required()
def profile():
    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "Unauthorized", "message": "Account not found."}), 401
    return jsonify({"user": public_user(user)})


@auth_bp.patch("/auth/profile")
@jwt_required()
def update_profile():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not payload:
        return jsonify({"error": "Invalid Request", "message": "A non-empty JSON object is required."}), 400

    allowed_fields = {"name", "theme_preference", "notifications_enabled"}
    if not set(payload).issubset(allowed_fields):
        return jsonify({"error": "Validation Error", "message": "Only name, theme_preference, and notifications_enabled can be updated."}), 400

    user = db.session.get(User, int(get_jwt_identity()))
    if not user:
        return jsonify({"error": "Unauthorized", "message": "Account not found."}), 401

    updates = {}
    if "name" in payload:
        name = payload["name"]
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
            return jsonify({"error": "Validation Error", "message": "Name must contain 1 to 100 characters."}), 400
        updates["name"] = name.strip()

    if "theme_preference" in payload:
        theme = payload["theme_preference"]
        if not isinstance(theme, str) or theme not in {"dark", "light"}:
            return jsonify({"error": "Validation Error", "message": "Theme must be dark or light."}), 400
        updates["theme_preference"] = theme

    if "notifications_enabled" in payload:
        notifications_enabled = payload["notifications_enabled"]
        if not isinstance(notifications_enabled, bool):
            return jsonify({"error": "Validation Error", "message": "Desktop notification preference must be a boolean."}), 400
        updates["notifications_enabled"] = notifications_enabled

    for field, value in updates.items():
        setattr(user, field, value)
    db.session.commit()
    return jsonify({"user": public_user(user)})
