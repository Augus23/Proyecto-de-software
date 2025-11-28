from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from src.web.handlers.auth import has_permission, login_required
from src.core import board
from src.web.controllers.validaciones.validacion_flag import (
    validar_flag_toggle,
)

bp = Blueprint("flags", __name__, url_prefix="/flags")


@bp.get("/")
@login_required
@has_permission(permiso_code="admin_index")
def flags_index():
    """
    Muestra el panel de administración de flags del sistema.

    Obtiene todas las banderas (flags) del sistema desde la capa de negocio
    y las renderiza en la plantilla principal de administración.

    Returns:
        Response: La plantilla HTML 'flags.html' con la lista de flags.
    """
    flags = board.list_flags()
    return render_template("flags.html", flags=flags)


@bp.post("/toggle_flag/<int:flag_id>")
@login_required
@has_permission(permiso_code="admin_index")
def toggle_flag(flag_id):
    """
    Cambia el estado de una flag del sistema (por ejemplo, el modo de
    mantenimiento).

    Permite activar o desactivar una flag, validando los datos mediante las
    funciones del módulo de validaciones.

    Args:
        flag_id (int): ID de la flag que se desea modificar.

    Returns:
        Response:
            - Redirige nuevamente al panel de administración de flags.
            - Muestra mensajes flash de error o éxito según corresponda.
    """

    flag = board.get_flag_by_id(flag_id)

    new_value = True if request.form.get("value_switch") == "1" else False
    message = (request.form.get("message") or "").strip()

    is_valid, error = validar_flag_toggle(
        new_value=new_value,
        message=message,
        flag_value=flag.value,
    )
    if not is_valid:
        flash(error, "error")
        return redirect(url_for("flags.flags_index"))

    # Persistir cambios
    flag.value = new_value
    flag.updated_by_id = session.get("user_id")
    flag.message = message if new_value else ""  # lo limpia al desactivar
    board.update_flag(flag)

    flash("Flag actualizado correctamente.", "success")
    return redirect(url_for("flags.flags_index"))
