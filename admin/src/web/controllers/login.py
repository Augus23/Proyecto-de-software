from flask import Blueprint,render_template, session, request
from src.core.login import existo as db_existo

bp = Blueprint('login', __name__, url_prefix='/login')

@bp.route('/')
def formulario():
    return render_template('login.html')

@bp.route('/verificar', methods=['POST'])
def verificar():
    email = request.form['email']
    password = request.form['password']
    existo = db_existo(email, password)
    if existo is not None:
        session['logged_in'] = True
        return render_template('home.html', logged_in=True)
    else:
        return render_template('login.html', error="Credenciales inválidas", logged_in=False)