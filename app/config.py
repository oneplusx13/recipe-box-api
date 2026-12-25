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


class TestingConfig(Config):
    TESTING = True
    DATABASE = "instance/test_recipes.db"
    SQLALCHEMY_DATABASE_URI = "sqlite:///test_recipes.db"


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
}