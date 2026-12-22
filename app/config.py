import os


class Config:
    DEBUG = False
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRES_MINUTES = 60
    DATABASE = "recipes.db"


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"
    JWT_SECRET = "dev-secret-change-me"


class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "prod_recipes.db"
    JWT_SECRET = os.environ.get("JWT_SECRET")

    if not JWT_SECRET:
        raise RuntimeError(
            "JWT_SECRET environment variable must be set for ProductionConfig"
        )


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}