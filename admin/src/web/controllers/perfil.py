from flask import Blueprint, session, render_template, redirect, url_for
from src.web.handlers.auth import login_required
from src.core import auth

bp = Blueprint("perfil", __name__, url_prefix="/perfil")


@bp.get("/")
@login_required
def mostrar_perfil():
    """Muestra el perfil del usuario autenticado.

    Obtiene los datos del usuario actual desde la sesión y renderiza
    la plantilla de perfil con su información.

    Returns:
        Response: Página HTML con el perfil del usuario o redirección
        al login si no hay sesión activa.
    """
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login.formulario"))

    user = auth.get_user_by_id(user_id)
    return render_template("perfil.html", user=user)
