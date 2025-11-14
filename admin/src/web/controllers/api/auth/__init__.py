from flask import Blueprint

bp = Blueprint("api_auth", __name__, url_prefix="/api/auth")


def init_app(app):

    app.register_blueprint(bp)
