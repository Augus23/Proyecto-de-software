from flask import Flask, render_template, request
from flask_session import Session
from src.core import database
from src.web.handlers import error
from src.web.config import config
from src.web.storage import storage
from src.core import seeds
from src.web.controllers.sitio_controller import bp as sitio_bp
from src.web.controllers.login import bp as login_bp
from src.web.controllers.perfil import bp as perfil_bp
from src.web.controllers.usuarios import bp as usuarios_bp
from src.web.controllers.tags import bp as tags_bp
from src.web.controllers.flags import bp as flags_bp
from src.web.controllers.middlewares import register_middlewares
from src.web.handlers.auth import is_authenticated
from src.core.auth import has_permission_code
from src.web.controllers.api.sitios.listar import sites_api
from src.web.controllers.api.favoritos.listar import favorites
from src.web.controllers.api.sitios.detalle import sites_detail_api
from src.web.controllers.api.reviews.listar import reviews_api
from flask_cors import CORS
from src.web.controllers.review_controller import bp as reviews_bp
from src.web.controllers.api.reviews import (
    crear as _reviews_crear,  # noqa: F401
    eliminar as _reviews_eliminar,  # noqa: F401
    obtener as _reviews_obtener,  # noqa: F401
)

session_manager = Session()


def create_app(env="development", static_folder="../../static"):
    app = Flask(__name__, static_folder=static_folder)
    app.config.from_object(config[env])

    # ✅ Usar orígenes desde la configuración (dev y prod)
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": app.config.get("CORS_ORIGINS", []),
            }
        },
        supports_credentials=True,
    )


    @app.after_request
    def add_cors_headers(resp):
        origin = request.headers.get("Origin")
        allowed = set(app.config.get("CORS_ORIGINS", []))
        if origin in allowed:
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Vary"] = "Origin"
            resp.headers["Access-Control-Allow-Credentials"] = "true"
            resp.headers["Access-Control-Allow-Headers"] = (
                "Content-Type, Authorization, X-Requested-With"
            )
            resp.headers["Access-Control-Allow-Methods"] = (
                "GET,POST,PUT,PATCH,DELETE,OPTIONS"
            )
        return resp

    # Initialize session
    session_manager.init_app(app)
    # Initialize database
    database.init_app(app)
    # Initialize Minio
    storage.init_app(app)

    # Blueprints de autenticación OAuth
    from src.web.controllers.api.auth.google import init_oauth

    init_oauth(app)
    from src.web.controllers.api.auth import init_app as init_auth

    init_auth(app)

    # Flags for maintenance mode
    register_middlewares(app)

    @app.route("/")
    def home():
        return render_template("home.html")

    # importar blueprints
    app.register_blueprint(sitio_bp)
    app.register_blueprint(login_bp)
    app.register_blueprint(perfil_bp)
    app.register_blueprint(usuarios_bp)
    app.register_blueprint(tags_bp)
    app.register_blueprint(flags_bp)
    app.register_blueprint(sites_api)
    app.register_blueprint(favorites)
    app.register_blueprint(reviews_api)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(sites_detail_api)

    @app.route("/moderacion_resenas")
    def moderacion_resenas():
        return render_template("moderacion_resenas.html")

    @app.route("/validacion_propuestas")
    def validacion_propuestas():
        return render_template("validacion_propuestas.html")

    # Register error handlers
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_error)

    # Register commands
    @app.cli.command("reset-db")
    def reset_db():
        database.reset_db()

    @app.cli.command("seed-db")
    def seed_db():
        seeds.run()

    # Add to jinja
    app.jinja_env.globals.update(is_authenticated=is_authenticated)
    app.jinja_env.globals.update(has_permission=has_permission_code)

    return app
