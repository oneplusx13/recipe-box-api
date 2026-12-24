from flask import Flask, g, jsonify

from app.config import CONFIG_MAP
from app.extensions import db as sqlalchemy_db
from .db import init_db


def create_app(config_name="development"):
    app = Flask(__name__)

    config_class = CONFIG_MAP.get(config_name)
    if config_class is None:
        raise ValueError(f"Unknown config_name: {config_name}")
    app.config.from_object(config_class)

    if config_name == "production" and not app.config.get("JWT_SECRET"):
        raise RuntimeError("JWT_SECRET environment variable must be set in production")

    sqlalchemy_db.init_app(app)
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

    return app