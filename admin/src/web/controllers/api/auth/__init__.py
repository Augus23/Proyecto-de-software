from flask import Blueprint, redirect, request  # noqa: F401
import os

bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")


def init_app(app):
    """Inicializa los blueprints de autenticación.

    Registra los blueprints de autenticación (api_auth y google)
    en la aplicación Flask y configura la ruta catch-all.

    Args:
        app: Instancia de la aplicación Flask.
    """
    from . import google, session  # noqa: F401

    app.register_blueprint(bp)
    app.register_blueprint(google.bp)

    register_catch_all(app)


def register_catch_all(app):
    """Registra una ruta catch-all para /api/auth/*

    Captura todas las rutas no definidas bajo /api/auth/ y redirige
    al portal con un parámetro de error.

    Args:
        app: Instancia de la aplicación Flask.
    """

    @app.route("/api/auth/<path:invalid_path>")
    def auth_catch_all(invalid_path):
        """Captura todas las rutas no existentes en /api/auth/*

        Redirige al usuario al portal con un parámetro de error cuando
        intenta acceder a una ruta no definida en /api/auth/.

        Args:
            invalid_path (str): Ruta inválida solicitada.

        Returns:
            Response: Redirección 302 al portal con parámetro error=not_found.
        """
        portal_url = os.getenv("PORTAL_URL", "http://localhost:5173")
        return redirect(f"{portal_url}/?error=not_found"), 302
