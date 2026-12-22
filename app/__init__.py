import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import Flask, current_app, g, jsonify, request
from jose import jwt
from werkzeug.security import check_password_hash, generate_password_hash

from app.config import CONFIG_MAP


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


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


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

    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""

        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400

        db = get_db()
        user = db.execute(
            "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "Invalid credentials"}), 401

        now = datetime.now(timezone.utc)
        expires_minutes = current_app.config["JWT_EXPIRES_MINUTES"]
        payload = {
            "sub": str(user["id"]),
            "role": user["role"],
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
        }
        access_token = jwt.encode(
            payload,
            current_app.config["JWT_SECRET"],
            algorithm=current_app.config["JWT_ALGORITHM"],
        )

        return jsonify({
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"],
            },
        }), 200

    @app.get("/recipes")
    def list_recipes():
        db = get_db()
        rows = db.execute(
            "SELECT id, title, ingredients, instructions, owner_id FROM recipes"
        ).fetchall()
        return jsonify([recipe_to_dict(row) for row in rows]), 200

    @app.get("/recipes/<int:recipe_id>")
    def get_recipe(recipe_id):
        db = get_db()
        row = db.execute(
            "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if row is None:
            return jsonify({"error": "Recipe not found"}), 404
        return jsonify(recipe_to_dict(row)), 200

    @app.post("/recipes")
    @token_required
    def create_recipe():
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        ingredients = data.get("ingredients")
        instructions = (data.get("instructions") or "").strip()

        if not title or not instructions:
            return jsonify({"error": "title and instructions are required"}), 400

        if isinstance(ingredients, list):
            ingredients_str = ", ".join(str(i).strip() for i in ingredients if str(i).strip())
        elif isinstance(ingredients, str):
            ingredients_str = ingredients.strip()
        else:
            return jsonify({"error": "ingredients must be a list or string"}), 400

        db = get_db()
        cursor = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, owner_id) VALUES (?, ?, ?, ?)",
            (title, ingredients_str, instructions, g.user_id),
        )
        db.commit()

        row = db.execute(
            "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return jsonify(recipe_to_dict(row)), 201

    @app.patch("/recipes/<int:recipe_id>")
    @token_required
    def update_recipe(recipe_id):
        db = get_db()
        row = db.execute(
            "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if row is None:
            return jsonify({"error": "Recipe not found"}), 404

        if g.user_role != "admin" and row["owner_id"] != g.user_id:
            return jsonify({"error": "Forbidden"}), 403

        data = request.get_json(silent=True) or {}
        title = data.get("title", row["title"])
        instructions = data.get("instructions", row["instructions"])
        ingredients = data.get("ingredients", row["ingredients"])

        if isinstance(ingredients, list):
            ingredients_str = ", ".join(str(i).strip() for i in ingredients if str(i).strip())
        else:
            ingredients_str = str(ingredients)

        db.execute(
            "UPDATE recipes SET title = ?, ingredients = ?, instructions = ? WHERE id = ?",
            (title, ingredients_str, instructions, recipe_id),
        )
        db.commit()

        updated = db.execute(
            "SELECT id, title, ingredients, instructions, owner_id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        return jsonify(recipe_to_dict(updated)), 200

    @app.delete("/recipes/<int:recipe_id>")
    @token_required
    def delete_recipe(recipe_id):
        db = get_db()
        row = db.execute(
            "SELECT id, owner_id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if row is None:
            return jsonify({"error": "Recipe not found"}), 404

        if g.user_role != "admin" and row["owner_id"] != g.user_id:
            return jsonify({"error": "Forbidden"}), 403

        db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        db.commit()
        return jsonify({"message": f"Recipe {recipe_id} deleted"}), 200

    return app