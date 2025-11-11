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

bp = Blueprint("flags", __name__, url_prefix="/flags")


@bp.get("/")
@login_required
@has_permission(permiso_code="admin_index")
def flags_index():
    flags = board.list_flags()
    return render_template("flags.html", flags=flags)


@bp.post("/toggle_flag/<int:flag_id>")
@login_required
@has_permission(permiso_code="admin_index")
def toggle_flag(flag_id):
    flag = board.get_flag_by_id(flag_id)

    new_value = True if request.form.get("value_switch") == "1" else False
    message = (request.form.get("message") or "").strip()

    # Si se intenta activar, el mensaje es obligatorio
    msg = (
        "Debe ingresar un mensaje antes de activar el modo de "
        "mantenimiento."
    )
    if new_value and not message:
        flash(msg, "error")
        return redirect(url_for("flags.flags_index"))

    if message and len(message) > 160:
        flash("El mensaje no puede superar los 160 caracteres.", "error")
        return redirect(url_for("flags.flags_index"))

    # Si se intenta guardar un mensaje sin activar el modo y antes también
    # estaba inactivo
    if not new_value and not flag.value and message:
        flash(
            "No puede ingresar un mensaje si no está activando el modo de "
            "mantenimiento.",
            "error",
        )
        return redirect(url_for("flags.flags_index"))

    # Persistir cambios
    flag.value = new_value
    flag.updated_by_id = session.get("user_id")
    flag.message = message if new_value else ""  # lo limpia al desactivar
    board.update_flag(flag)

    flash("Flag actualizado correctamente.", "success")
    return redirect(url_for("flags.flags_index"))
