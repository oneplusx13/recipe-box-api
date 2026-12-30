import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    JWT_SECRET = os.environ.get("JWT_SECRET", "dev-jwt-secret")
    JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "instance/recipes.db"
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///recipes.db"
    )
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300
    SLOW_SERVICE_URL = os.environ.get("SLOW_SERVICE_URL", "http://127.0.0.1:5001")


class TestingConfig(Config):
    TESTING = True
    DATABASE = "instance/test_recipes.db"
    SQLALCHEMY_DATABASE_URI = "sqlite:///test_recipes.db"
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300
    SLOW_SERVICE_URL = os.environ.get("SLOW_SERVICE_URL", "http://127.0.0.1:5001")


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
}