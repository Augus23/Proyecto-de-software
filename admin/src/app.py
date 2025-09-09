from flask import Flask, render_template
from src.hanlders import error

def create_app(env="development" , static_folder=""):
    app = Flask(__name__)

    @app.route('/')
    def home(): 
        return render_template('home.html')
    
    app.register_error_handler(404, error.not_found)
    app.register_error_handler(401, error.unauthorized)
    app.register_error_handler(500, error.internal_error)
    
    return app

