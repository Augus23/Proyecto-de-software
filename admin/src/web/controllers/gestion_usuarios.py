from flask import Blueprint,render_template, session, request, redirect, url_for, flash
from src.core import auth

bp = Blueprint('gestion_usuarios', __name__, url_prefix='/gestion_usuarios')

@bp.get('/')
def listar_usuarios(): 
    usuarios = auth.list_users()
    return render_template('gestion_usuarios.html',usuarios=usuarios)
    