from flask import Blueprint, session, render_template, redirect, url_for
from web.handlers.auth import login_required
from src.core import auth  # donde está tu modelo User

bp = Blueprint('perfil', __name__, url_prefix='/perfil')

@bp.get('/')
@login_required
def mostrar_perfil():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('login.formulario'))

    user = auth.get_user_by_id(user_id)
    return render_template('perfil.html', user=user)
