import os

from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()


class RecipesConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    JWT_SECRET = os.environ.get("JWT_SECRET", "dev-jwt-secret")
    JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
    INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN", "")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "RECIPES_DATABASE_URL", "sqlite:///recipes.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PORT = int(os.environ.get("RECIPES_PORT", 5002))
    DEBUG = True


def create_app(config_class=RecipesConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db, directory="migrations_recipes")

    from . import models  # noqa: F401
    from .routes import recipes_bp

    app.register_blueprint(recipes_bp)

    return app