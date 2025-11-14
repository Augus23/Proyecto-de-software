from flask import Flask
from flask_session import Session
from src.core import database
from src.web.handlers import error
from src.web.config import config
from flask_cors import CORS


def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    database.init_app(app)
    Session(app)

    # CORS
    CORS(app, origins=app.config.get("CORS_ORIGINS", ["*"]))

    # Blueprints
    from src.web.controllers.api.auth import init_app as init_auth

    init_auth(app)

    # Inicializar OAuth
    from src.web.controllers.api.auth.google import init_oauth

    init_oauth(app)

    # Register error handlers
    app.register_error_handler(404, error.not_found)  # ← sin "_error"
    app.register_error_handler(401, error.unauthorized)  # ← sin "_error"
    app.register_error_handler(500, error.internal_error)  # ← sin "_error"

    @app.cli.command()
    def reset_db():
        database.reset_db()

    @app.cli.command()
    def seed_db():
        from src.core import seeds

        seeds.run()

    return app
