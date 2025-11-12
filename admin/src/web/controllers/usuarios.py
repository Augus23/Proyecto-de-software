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
import re

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


@bp.get("/")
@login_required
@has_permission(permiso_code="user_index")
def listar_usuarios():
    filtros = request.args.to_dict()
    page = filtros.pop("page", 1)
    page = int(page)
    offset = (page - 1) * PER_PAGE
    # Validar nombres de filtros permitidos
    filtros_validos = {"email", "active", "role_id", "order", "page"}
    filtros_invalidos = set(filtros) - filtros_validos
    if filtros_invalidos:
        flash(f"Filtro inválido: {', '.join(filtros_invalidos)}", "error")
        filtros = {k: v for k, v in filtros.items() if k in filtros_validos}
    # Validar valores permitidos
    if filtros.get("order") not in (None, "asc", "desc", ""):
        flash('Valor inválido para "orden"; se usará ascendente.', "error")
        filtros["order"] = "asc"
    if filtros.get("active") not in (None, "true", "false", ""):
        flash('Valor inválido para "estado".', "error")
        filtros.pop("active")
    order = filtros.pop("order", "asc")

    filtros = {k: v for k, v in filtros.items() if v != ""}
    usuarios = auth.list_users(order, limit=PER_PAGE, offset=offset, **filtros)
    roles = auth.list_roles()

    total = auth.count_users_filtrados(**filtros)
    total_pages = math.ceil(total / PER_PAGE)

    return render_template(
        "/usuarios/usuarios.html",
        usuarios=usuarios,
        roles=roles,
        page=page,
        total_pages=total_pages,
        total=total,
        filtros=filtros,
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

    campos_requeridos = ["name", "surname", "email", "password", "role_id"]
    if not all(data.get(c) for c in campos_requeridos):
        flash("Todos los campos son obligatorios.", "error")
        return redirect(url_for("usuarios.crear_usuario_form"))

    if not re.match(r"[^@]+@[^@]+\.[^@]+", data["email"]):
        flash("El formato del email no es válido.", "error")
        return redirect(url_for("usuarios.crear_usuario_form"))

    if auth.list_users(email=data["email"]):
        flash("El email ya está en uso.", "error")
        return redirect(url_for("usuarios.crear_usuario_form"))
    if len(data["password"]) <= 3:
        flash("La contraseña debe tener al menos 2 caracteres.", "error")
        return redirect(url_for("usuarios.crear_usuario_form"))
    role_value = data.get("role_id")
    role_ids_str = [str(r.id) for r in auth.list_roles()]
    if role_value not in role_ids_str:
        flash("Rol inválido.", "error")
        return redirect(url_for("usuarios.crear_usuario_form"))
    data["role_id"] = int(role_value)

    auth.create_user(**data)
    flash("Usuario creado exitosamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.post("/eliminar/<int:user_id>")
@login_required
@has_permission(permiso_code="user_destroy")
def eliminar(user_id):
    user = auth.get_user_by_id(user_id)
    if user:
        auth.delete_user(user)
        flash("Usuario eliminado exitosamente.", "success")
    else:
        flash("Usuario no encontrado", "error")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.get("/editar/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def editar(user_id):
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    roles = auth.list_roles()
    return render_template("/usuarios/editar.html", user=user, roles=roles)


@bp.post("/editar/usuario/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def actualizar(user_id):
    data = request.form.to_dict()
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    if "email" in data:
        if not re.match(r"[^@]+@[^@]+\.[^@]+", data["email"]):
            flash("El formato del email no es válido.", "error")
            return redirect(url_for("usuarios.editar", user_id=user_id))

        existing_user = auth.list_users(email=data["email"])
        if existing_user and existing_user[0].id != user_id:
            flash("El email ya está en uso.", "error")
            return redirect(url_for("usuarios.editar", user_id=user_id))
    if "role_id" in data and data["role_id"] != "":
        role_value = data["role_id"]
        role_ids_str = [str(r.id) for r in auth.list_roles()]
        if role_value not in role_ids_str:
            flash("Rol inválido.", "error")
            return redirect(url_for("usuarios.editar", user_id=user_id))
        data["role_id"] = int(role_value)

    auth.editar_usuario(user_id, **data)
    flash("Usuario actualizado exitosamente", "success")
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.post("/bloquear/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def bloquear_usuario(user_id):
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    user.active = False
    flash("Usuario bloqueado correctamente.", "success")
    auth.editar_usuario(user_id, active=False)
    return redirect(url_for("usuarios.listar_usuarios"))


@bp.post("/desbloquear/<int:user_id>")
@login_required
@has_permission(permiso_code="user_update")
def desbloquear_usuario(user_id):
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    user.active = True
    auth.editar_usuario(user_id, active=True)
    flash("Usuario desbloqueado correctamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))
