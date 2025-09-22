from flask import Blueprint, session, render_template, redirect, url_for
from src.core import board  # donde está tu modelo User

bp = Blueprint('perfil', __name__, url_prefix='/perfil')

@bp.get('/')
def mostrar_perfil():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login.formulario'))

    user = board.get_user_by_id(user_id)
    return render_template('perfil.html', user=user)
