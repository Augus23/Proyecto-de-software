from os import environ
from datetime import timedelta
import os  # NOQA:
from dotenv import load_dotenv
from src.constants import (  # noqa
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    PORTAL_URL,
    SESSION_TYPE,
    SESSION_PERMANENT,
    PERMANENT_SESSION_LIFETIME,
)

load_dotenv()

# Variables de OAuth - ahora importadas desde constants.py
# GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, PORTAL_URL ya están importados arriba


class Config:

    TESTING = False
    SECRET_KEY = "your_secret_key_here"
    SESSION_TYPE = SESSION_TYPE
    CORS_ORIGINS = ["*"]
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "pool_recycle": 60,
        "pool_pre_ping": True,
    }
    PERMANENT_SESSION_LIFETIME = timedelta(
        seconds=int(PERMANENT_SESSION_LIFETIME)
    )


class ProductionConfig(Config):
    MINIO_SERVER = "minio.proyecto2025.linti.unlp.edu.ar"
    MINIO_ACCESS_KEY = "45TdezHMYBTmZSX81xpI"
    MINIO_SECRET_KEY = "xIJ45RTN9WkJnQzAdlSSVxyipSDe7CrQWB3Qs2uJ"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo07"
    CORS_ORIGINS = ["*"]
    SQLALCHEMY_ENGINES = {"default": environ.get("DATABASE_URL")}
    SESSION_COOKIE_SAMESITE = "None"
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True


class DevelopmentConfig(Config):
    SECRET_KEY = "your_development_secret_key"

    DB_USER = environ.get("DB_USER") or "postgres"
    DB_PASSWORD = environ.get("DB_PASSWORD") or "admin"
    DB_HOST = environ.get("DB_HOST") or "localhost"
    DB_PORT = environ.get("DB_PORT") or "5432"
    DB_NAME = environ.get("DB_NAME") or "grupo07"
    DB_SCHEME = "postgresql+psycopg2"

    DB_URL = (
        f"{DB_SCHEME}://{DB_USER}:{DB_PASSWORD}@"
        f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    SQLALCHEMY_ENGINES = {"default": DB_URL}

    MINIO_SERVER = "minio.proyecto2025.linti.unlp.edu.ar"
    MINIO_ACCESS_KEY = "45TdezHMYBTmZSX81xpI"
    MINIO_SECRET_KEY = "xIJ45RTN9WkJnQzAdlSSVxyipSDe7CrQWB3Qs2uJ"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo07"

    DB_USER = environ.get("DB_USER") or "postgres"
    DB_PASSWORD = environ.get("DB_PASSWORD") or "admin"
    DB_HOST = environ.get("DB_HOST") or "localhost"
    DB_PORT = environ.get("DB_PORT") or "5432"
    DB_NAME = environ.get("DB_NAME") or "grupo07"
    DB_SCHEME = "postgresql+psycopg2"
    SQLALCHEMY_ENGINES = {
        "default": f"{DB_SCHEME}://{DB_USER}:{DB_PASSWORD}@"
        f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
    }


class TestingConfig(Config):
    TESTING = True


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}

# Tamaño de página para paginación. Debería ser 25. Lo bajamos para la muestra.
PER_PAGE = 2
