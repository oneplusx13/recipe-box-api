from datetime import datetime, timedelta, timezone

from flask import Blueprint, current_app, jsonify, request
from jose import jwt
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db
from .models import User

users_bp = Blueprint("users", __name__)


def _create_access_token(user: User, expires_minutes: int = 60) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "iat": now,
        "exp": now + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )


@users_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    role = (data.get("role") or "user").strip().lower()

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    existing = User.query.filter_by(email=email).first()
    if existing:
        return jsonify({"error": "email already registered"}), 409

    user = User(
        email=email,
        password_hash=generate_password_hash(password, method="pbkdf2:sha256"),
        role=role if role in {"user", "admin"} else "user",
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({"user": user.to_dict()}), 201


@users_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "invalid email or password"}), 401

    token = _create_access_token(user)
    return (
        jsonify(
            {
                "access_token": token,
                "token_type": "bearer",
                "user": user.to_dict(),
            }
        ),
        200,
    )