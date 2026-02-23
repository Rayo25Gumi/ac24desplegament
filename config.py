import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-key-cambiar-en-produccion"
    SQLALCHEMY_DATABASE_URI = "sqlite:///blog.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    DEBUG = False

    # Redis sesiones
    SESSION_TYPE = "redis"
    SESSION_REDIS = "redis://localhost:6379/0"

    # Redis cache
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = "redis://localhost:6379/1"
    CACHE_DEFAULT_TIMEOUT = 300


class DevelopmentConfig(Config):
    DEBUG = True