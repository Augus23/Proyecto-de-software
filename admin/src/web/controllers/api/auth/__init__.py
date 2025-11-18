from flask import Blueprint, redirect, request  # noqa: F401
import os

bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")


def init_app(app):
    """Inicializa los blueprints de autenticación."""
    from . import google, session  # noqa: F401

    app.register_blueprint(bp)
    app.register_blueprint(google.bp)

    register_catch_all(app)


def register_catch_all(app):
    """Registra una ruta catch-all para /api/auth/*"""

    @app.route("/api/auth/<path:invalid_path>")
    def auth_catch_all(invalid_path):
        """Captura todas las rutas no existentes en /api/auth/*"""
        portal_url = os.getenv("PORTAL_URL", "http://localhost:5173")
        return redirect(f"{portal_url}/?error=not_found"), 302
