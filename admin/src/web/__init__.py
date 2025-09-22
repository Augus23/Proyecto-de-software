from flask import Flask, render_template
from src.core import database
from web.handlers import error
from web.config import DevelopmentConfig, config

<<<<<<< HEAD
=======
from web.controllers import sitio_controller
>>>>>>> development

def create_app(env="development" , static_folder="../../static"):
    app = Flask(__name__,static_folder=static_folder)
    app.config.from_object(config[env])

    # Initialize database
    database.init_app(app)  
    
    @app.route('/')
    def home(): 
        return render_template('home.html')

    @app.route('/perfil')
    def perfil(): 
        return render_template('perfil.html')
    
    # importar el blueprint
    app.register_blueprint(sitio_controller.bp, url_prefix="/gestion_sitios")
    
    @app.route('/gestion_usuarios')
    def gestion_usuarios(): 
        return render_template('gestion_usuarios.html')
    
    @app.route('/moderacion_resenas')
    def moderacion_resenas(): 
        return render_template('moderacion_resenas.html')
    
    @app.route('/validacion_propuestas')
    def validacion_propuestas(): 
        return render_template('validacion_propuestas.html')
    
    # Register error handlers
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_error)

    #Register commands
    @app.cli.command("reset-db")
    def reset_db():
        database.reset_db()

    @app.cli.command("seed-db")
    def seed_db():
        database.seed_db()

    return app