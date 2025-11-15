from flask import Blueprint

bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")


def init_app(app):
    """Inicializa los blueprints de autenticación."""
    from . import google, session  # noqa: F401

    app.register_blueprint(bp)
    app.register_blueprint(google.bp)
