from os import environ
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()

# Variables de OAuth (fuera de la clase para importar directo)
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
PORTAL_URL = os.getenv("PORTAL_URL", "http://localhost:5173")


class Config:
    TESTING = False
    SECRET_KEY = "your_secret_key_here"
    SESSION_TYPE = "filesystem"
    CORS_ORIGINS = ["*"]
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "pool_recycle": 60,
        "pool_pre_ping": True,
    }
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    # También las dejamos acá para acceder desde app.config
    GOOGLE_CLIENT_ID = GOOGLE_CLIENT_ID
    GOOGLE_CLIENT_SECRET = GOOGLE_CLIENT_SECRET
    PORTAL_URL = PORTAL_URL

    # Sesión
    SESSION_TYPE = os.getenv("SESSION_TYPE", "filesystem")
    SESSION_PERMANENT = os.getenv("SESSION_PERMANENT", "True") == "True"
    PERMANENT_SESSION_LIFETIME = int(
        os.getenv("PERMANENT_SESSION_LIFETIME", "86400")
    )


class ProductionConfig(Config):
    CORS_ORIGINS = ["https://admin-grupo07.proyecto2025.linti.unlp.edu.ar"]
    SQLALCHEMY_ENGINES = {"default": environ.get("DATABASE_URL")}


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


class TestingConfig(Config):
    TESTING = True


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}

PER_PAGE = 2
