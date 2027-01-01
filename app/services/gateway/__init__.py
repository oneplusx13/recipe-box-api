import os

from flask import Flask


class GatewayConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    JWT_SECRET = os.environ.get("JWT_SECRET", "dev-jwt-secret")
    JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
    INTERNAL_SERVICE_TOKEN = os.environ.get(
        "INTERNAL_SERVICE_TOKEN", "dev-internal-secret"
    )
    USERS_SERVICE_URL = os.environ.get("USERS_SERVICE_URL", "http://127.0.0.1:5001")
    RECIPES_SERVICE_URL = os.environ.get(
        "RECIPES_SERVICE_URL", "http://127.0.0.1:5002"
    )
    REQUEST_TIMEOUT = float(os.environ.get("GATEWAY_TIMEOUT", 2.0))
    PORT = int(os.environ.get("GATEWAY_PORT", 5000))
    DEBUG = True


def create_app(config_class=GatewayConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    from .routes import gateway_bp

    app.register_blueprint(gateway_bp)

    return app