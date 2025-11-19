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


class Config:
    TESTING = False
    SECRET_KEY = "your_secret_key_here"
    SESSION_TYPE = SESSION_TYPE

    # Configuración de sesiones/cookies
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(
        seconds=int(PERMANENT_SESSION_LIFETIME)
    )

    # Configuración de cookies (por defecto desarrollo)
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_PATH = "/"

    CORS_ORIGINS = ["*"]
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_size": 10,
        "pool_recycle": 60,
        "pool_pre_ping": True,
    }


class ProductionConfig(Config):
    # Configuración de cookies para producción (subdominios)
    SESSION_COOKIE_SECURE = True  # ✅ Solo HTTPS
    SESSION_COOKIE_HTTPONLY = True  # ✅ Protección XSS
    SESSION_COOKIE_SAMESITE = "Lax"  # ✅ Para subdominios del mismo dominio
    SESSION_COOKIE_DOMAIN = (
        ".proyecto2025.linti.unlp.edu.ar"  # ✅ Compartir entre subdominios
    )
    SESSION_COOKIE_PATH = "/"

    # CORS específico para producción
    CORS_ORIGINS = [
        "https://grupo07.proyecto2025.linti.unlp.edu.ar",
        "https://admin-grupo07.proyecto2025.linti.unlp.edu.ar",
    ]

    MINIO_SERVER = "minio.proyecto2025.linti.unlp.edu.ar"
    MINIO_ACCESS_KEY = "45TdezHMYBTmZSX81xpI"
    MINIO_SECRET_KEY = "xIJ45RTN9WkJnQzAdlSSVxyipSDe7CrQWB3Qs2uJ"
    MINIO_SECURE = False
    MINIO_BUCKET = "grupo07"
    SQLALCHEMY_ENGINES = {"default": environ.get("DATABASE_URL")}
    SESSION_COOKIE_SAMESITE = "None"
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True


class DevelopmentConfig(Config):
    SECRET_KEY = "your_development_secret_key"

    # Configuración de cookies para desarrollo (localhost)
    SESSION_COOKIE_SECURE = False  # HTTP permitido
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_PATH = "/"
    # No setear DOMAIN en desarrollo (permite localhost)

    # CORS para desarrollo
    CORS_ORIGINS = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5000",
        "http://127.0.0.1:5000",
    ]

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


class TestingConfig(Config):
    TESTING = True


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}

# Tamaño de página para paginación. Debería ser 25. Lo bajamos para la muestra.
PER_PAGE = 2
