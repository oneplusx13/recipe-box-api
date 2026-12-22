import sqlite3
from functools import wraps

from flask import Flask, current_app, g, jsonify, request
from jose import jwt
from werkzeug.security import generate_password_hash

from app.config import CONFIG_MAP
from .db import get_db, init_db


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


def recipe_to_dict(row):
    ingredients_raw = row["ingredients"] or ""
    ingredients = [item.strip() for item in ingredients_raw.split(",") if item.strip()]
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": ingredients,
        "instructions": row["instructions"],
        "owner_id": row["owner_id"],
    }


def create_app(config_name="development"):
    app = Flask(__name__)

    config_class = CONFIG_MAP.get(config_name)
    if config_class is None:
        raise ValueError(f"Unknown config_name: {config_name}")
    app.config.from_object(config_class)

    if config_name == "production" and not app.config.get("JWT_SECRET"):
        raise RuntimeError("JWT_SECRET environment variable must be set in production")

    init_db(app)

    from .routes_auth import auth_bp
    from .routes_recipes import recipes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API is running"}), 200

    @app.post("/users")
    def create_user():
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        email = (data.get("email") or "").strip()
        password = data.get("password") or ""

        if not username or not email or not password:
            return jsonify({"error": "username, email, and password are required"}), 400

        password_hash = generate_password_hash(password, method="pbkdf2:sha256")
        db = get_db()
        try:
            cursor = db.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, 'user')",
                (username, email, password_hash),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "Username or email already exists"}), 409

        return jsonify({
            "id": cursor.lastrowid,
            "username": username,
            "email": email,
            "role": "user",
        }), 201

    @app.post("/register")
    def register():
        return create_user()

    return app