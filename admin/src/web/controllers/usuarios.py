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
def listar():
    filtros = request.args.to_dict()
    clean, page, order, limit, offset, errors = validate_list_filters(
        filtros, PER_PAGE
    )
    for msg in errors:
        flash(msg, "error")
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
        filtros=clean,  # sin 'order'
        order=order,  # order por separado
    )


@bp.get("/crear")
@login_required
@has_permission(permiso_code="user_new")
def crear_usuario_form():
    roles = auth.list_roles()
    return render_template("/usuarios/crear.html", roles=roles)


@bp.post("/crear")
@login_required
@has_permission(permiso_code="user_new")
def crear():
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
    user, err = require_user(user_id, auth)
    if err:
        flash(err, "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    auth.editar_usuario(user_id, active=True)
    flash("Usuario desbloqueado correctamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))
