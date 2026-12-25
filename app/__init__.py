from flask import Flask

from app.config import config_by_name
from app.extensions import cache, migrate
from app.routes_auth import auth_bp
from app.routes_recipes import recipes_bp


def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    from app.extensions import db as sqlalchemy_db

    sqlalchemy_db.init_app(app)
    migrate.init_app(app, sqlalchemy_db)
    cache.init_app(app)

    # Ensure models are imported so Flask-Migrate detects them
    from app import models  # noqa: F401

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp)

    return app