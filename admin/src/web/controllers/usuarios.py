import math
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)
from src.core import auth
from src.web.handlers.auth import has_permission
from src.web.handlers.auth import login_required
from src.web.config import PER_PAGE
from src.web.controllers.validaciones.validacion_usuarios import (
    validate_create_user,
    validate_update_user,
    validate_list_filters,
    require_user,
)

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


@bp.get("/", endpoint="listar_usuarios")
@login_required
@has_permission(permiso_code="user_index")
def listar_usuarios():
    """Lista usuarios con filtros y paginación.

    Usa validate_list_filters para sanear los filtros de la querystring,
    consulta al core y renderiza la plantilla de listado.

    Returns:
        flask.Response: Respuesta con la plantilla de listado renderizada.
    """
    filtros = request.args.to_dict()
    clean, page, order, limit, offset, errors = validate_list_filters(
        filtros, PER_PAGE
    )
    if errors:
        flash((errors)[0], "error")
    usuarios = auth.list_users(order, limit=limit, offset=offset, **clean)
    roles = auth.list_roles()

    total = auth.count_users_filtrados(**clean)
    total_pages = math.ceil(total / limit) if limit else 1

    return render_template(
        "/usuarios/usuarios.html",
        usuarios=usuarios,
        roles=roles,
        page=page,
        total_pages=total_pages,
        total=total,
        filtros=clean,
        order=order,
    )


@bp.get("/crear")
@login_required
@has_permission(permiso_code="user_new")
def crear_usuario_form():
    """Muestra el formulario de creación de usuario.

    Returns:
        flask.Response: Respuesta con la plantilla del formulario.
    """
    roles = auth.list_roles()
    return render_template("/usuarios/crear.html", roles=roles)


@bp.post("/crear")
@login_required
@has_permission(permiso_code="user_new")
def crear():
    """Crea un usuario a partir del formulario.

    Valida y normaliza los datos con validate_create_user. En caso de error
    muestra un mensaje y redirige al formulario.

    Returns:
        flask.Response: Redirección al listado o al formulario si hay errores.
    """
    data = request.form.to_dict()
    cleaned, err = validate_create_user(data, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.crear_usuario_form"))
    auth.create_user(**cleaned)
    flash("Usuario creado exitosamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.post("/eliminar/<int:user_id>")
@login_required
@has_permission(permiso_code="user_destroy")
def eliminar(user_id):
    """Elimina un usuario existente.

    Args:
        user_id (int): Identificador del usuario a eliminar.

    Returns:
    flask.Response: Redirección al listado
    con el resultado de la operación.
    """
    user, err = require_user(user_id, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    auth.delete_user(user)
    flash("Usuario eliminado exitosamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.get("/editar/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def editar(user_id):
    """Muestra el formulario de edición de un usuario.

    Args:
        user_id (int): Identificador del usuario a editar.

    Returns:
        flask.Response: Respuesta con la plantilla de edición o
        redirección si no existe.
    """
    user, err = require_user(user_id, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    roles = auth.list_roles()
    return render_template("/usuarios/editar.html", user=user, roles=roles)


@bp.post("/editar/usuario/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def actualizar(user_id):
    """Actualiza los datos de un usuario.

    Valida y normaliza los datos con validate_update_user. Si el usuario no
    existe o hay errores de validación, muestra mensajes y redirige.

    Args:
        user_id (int): Identificador del usuario a actualizar.

    Returns:
        flask.Response: Redirección al listado o a la edición si hay errores.
    """
    user, err_user = require_user(user_id, auth)
    if err_user:
        flash(err_user, "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    data = request.form.to_dict()
    cleaned, err = validate_update_user(data, user_id, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.editar", user_id=user_id))
    auth.editar_usuario(user_id, **cleaned)
    flash("Usuario actualizado exitosamente", "success")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.post("/bloquear/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def bloquear_usuario(user_id):
    """Bloquea (desactiva) un usuario.

    Args:
        user_id (int): Identificador del usuario a bloquear.
    Returns:
        flask.Response: Redirección al listado
        con el resultado de la operación.
    """
    user, err = require_user(user_id, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    auth.editar_usuario(user_id, active=False)
    flash("Usuario bloqueado correctamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.post("/desbloquear/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def desbloquear_usuario(user_id):
    """Desbloquea (activa) un usuario.

    Args:
        user_id (int): Identificador del usuario a desbloquear.
    Returns:
        flask.Response: Redirección al listado
        con el resultado de la operación.
    """
    user, err = require_user(user_id, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    auth.editar_usuario(user_id, active=True)
    flash("Usuario desbloqueado correctamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))
