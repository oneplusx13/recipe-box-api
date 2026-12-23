import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import current_app, g, jsonify, request
from jose import jwt
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db


def register_user(username, email, password):
    if not username or not email or not password:
        return {"error": "username, email, and password are required"}, 400

    password_hash = generate_password_hash(password, method="pbkdf2:sha256")
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, 'user')",
            (username, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return {"error": "Username or email already exists"}, 409

    return {
        "id": cursor.lastrowid,
        "username": username,
        "email": email,
        "role": "user",
    }, 201


def login_user(username, password):
    if not username or not password:
        return {"error": "username and password are required"}, 400

    db = get_db()
    user = db.execute(
        "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        return {"error": "Invalid credentials"}, 401

    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=current_app.config["JWT_EXPIRES_MINUTES"])
    payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }

    access_token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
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
                algorithms=[current_app.config["JWT_ALGORITHM"]],
            )
            g.user_id = int(payload["sub"])
            g.user_role = payload.get("role", "user")
        except (jwt.JWTError, KeyError, ValueError, TypeError):
            return jsonify({"error": "Invalid or expired token"}), 401

        return f(*args, **kwargs)

    return decorated