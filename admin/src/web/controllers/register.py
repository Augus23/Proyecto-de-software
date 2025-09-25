from src.core import auth
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash

bp = Blueprint('register', __name__, url_prefix='/register')

@bp.get('/')
def formulario():
    return render_template('register.html')

@bp.post('/registrar')
def registrar():
    data = request.form
    if auth.list_users(email=data.get('email')):
        flash('El email ya está en uso', 'error')
        return redirect(url_for('register.formulario'))
    user = auth.create_user(**data)
    if user:
        flash('Registro exitoso. Puedes iniciar sesión.')
        return redirect(url_for('login.formulario'))
    else:
        flash('Error en el registro. Inténtalo de nuevo.')
        return redirect(url_for('register.formulario'))