from flask import Flask, render_template
from web.handlers import error
from web.config import config

def create_app(env="development" , static_folder="../../static"):
    app = Flask(__name__,static_folder=static_folder)
    app.config.from_object(config[env])

    @app.route('/')
    def home(): 
        return render_template('home.html')

    @app.route('/perfil')
    def perfil(): 
        return render_template('perfil.html')
    
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_error)
    
    return app