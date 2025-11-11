from src.core import auth
from flask import Blueprint, render_template, request, redirect, url_for, flash
import re

bp = Blueprint('register', __name__, url_prefix='/register')

@bp.get('/')
def formulario():
    return render_template('register.html')

@bp.post('/registrar')
def registrar():
    data = request.form
    campos_requeridos = ['name', 'surname', 'email', 'password']
    if not all(data.get(c) for c in campos_requeridos):
        flash('Todos los campos son obligatorios.', 'error')
        return redirect(url_for('register.formulario'))
    if auth.list_users(email=data.get('email')):
        flash('El email ya está en uso', 'error')
        return redirect(url_for('register.formulario'))
    
    if not re.match(r"[^@]+@[^@]+\.[^@]+", data.get('email')):
        flash('El formato del email no es válido.', 'error')
        return redirect(url_for('register.formulario'))
    user = auth.create_user(**data)
    if user:
        flash('Registro exitoso. Puedes iniciar sesión.')
        return redirect(url_for('login.formulario'))
    else:
        flash('Error en el registro. Inténtalo de nuevo.')
        return redirect(url_for('register.formulario'))