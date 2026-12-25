from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import current_app, g, jsonify, request
from jose import JWTError, jwt
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db
from app.extensions import db
from app.models import User


def register_user(username, email, password):
    username = (username or "").strip()
    email = (email or "").strip()
    password = password or ""

    if not username or not email or not password:
        return {"error": "username, email, and password are required"}, 400

    password_hash = generate_password_hash(password, method="pbkdf2:sha256")
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        role="user",
    )

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "Username or email already exists"}, 409

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
    }, 201


def login_user(username, password):
    username = (username or "").strip()
    password = password or ""

    if not username or not password:
        return {"error": "username and password are required"}, 400

    sqlite_db = get_db()
    user = sqlite_db.execute(
        "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        return {"error": "Invalid credentials"}, 401

    now = datetime.now(timezone.utc)
    expires_minutes = current_app.config.get("JWT_EXPIRES_MINUTES", 60)
    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
    }

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm=current_app.config.get("JWT_ALGORITHM", "HS256"),
    )

    return {
        "access_token": token,
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
        },
    }, 200


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = parts[1]
        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=[current_app.config.get("JWT_ALGORITHM", "HS256")],
            )
            g.user_id = int(payload["sub"])
            g.user_role = payload.get("role", "user")
        except (JWTError, KeyError, ValueError):
            return jsonify({"error": "Invalid or expired token"}), 401

        return f(*args, **kwargs)

    return decorated