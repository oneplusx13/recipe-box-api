import os

from flask import Flask, jsonify

from . import models  # noqa: F401 - registers User on db.metadata for migrations
from .extensions import db, migrate
from .routes import users_bp


class UsersConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    JWT_SECRET = os.environ.get("JWT_SECRET", "dev-jwt-secret")
    JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "USERS_DATABASE_URL", "sqlite:///users.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = True


def create_app(config_class=UsersConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db, directory="app/services/users/migrations")

    app.register_blueprint(users_bp)

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"service": "users", "status": "ok"}), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5001, debug=True)