from flask import (
    Blueprint,
    render_template,
    session,
    request,
    redirect,
    url_for,
    flash,
)
from src.core import auth
from src.core import board
from src.web.handlers.auth import login_required

bp = Blueprint("login", __name__, url_prefix="/login")


@bp.get("/")
def formulario():
    """
    Muestra el formulario de inicio de sesión.

    Returns:
        Response: Renderiza la plantilla 'login.html' con el formulario de login.
    """
    return render_template("login.html")


@bp.post("/verificar")
def verificar():
    """
    Procesa el inicio de sesión del usuario.

    Args:
        request (Request): Contiene los datos enviados desde el formulario de login.

    Returns:
        Response: Redirige al panel principal si las credenciales son válidas,
        de lo contrario muestra un mensaje de error y recarga el formulario.
    """
    email = request.form["email"]
    password = request.form["password"]
    user = auth.iniciar_sesion(email, password)
    if not user:
        flash("Credenciales inválidas. Inténtalo de nuevo.")
        return redirect(url_for("login.formulario"))
    elif not user.active:
        flash("Tu cuenta está bloqueada. Contacta al administrador.")
        return redirect(url_for("login.formulario"))

    # Si hay flag de mantenimiento admin activo solo permitimos superadmins
    flag = board.get_flag_by_code("admin_maintenance_mode")
    if flag and getattr(flag, "value", False):
        is_super = getattr(user, "is_admin", False)
        if not is_super:
            return render_template("maintenance.html", flag=flag)

    session["user_id"] = user.id
    session.permanent = True
    return redirect(url_for("home"))


@bp.get("/logout")
@login_required
def logout():
    """
    Cierra la sesión actual del usuario.

    Returns:
        Response: Elimina los datos de sesión y redirige al formulario de login.
    """
    session.clear()
    flash("La sesión se cerró correctamente.")
    return redirect(url_for("login.formulario"))
