import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    DEBUG = False
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRES_MINUTES = 60
    DATABASE = "recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, DATABASE)}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "instance/recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, DATABASE)}"
    JWT_SECRET = "dev-secret-change-me"


class TestingConfig(Config):
    DEBUG = True
    DATABASE = "test_recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, DATABASE)}"
    JWT_SECRET = "test-secret-change-me"


class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "prod_recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, DATABASE)}"
    JWT_SECRET = os.environ.get("JWT_SECRET")


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}