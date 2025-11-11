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


"""
Módulo de gestión de usuarios.

Permite listar, crear, editar, eliminar, bloquear y desbloquear usuarios.
Cada operación está protegida por autenticación y verificación de permisos.
Incluye validaciones básicas de formato de email y existencia previa.
"""

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")


@bp.get("/")
@login_required
@has_permission(permiso_code="user_index")
def listar_usuarios():
    """
    Lista los usuarios del sistema.

    Muestra los usuarios paginados, aplicando filtros y ordenamientos 
    según los parámetros recibidos por query string.

    Returns:
        Response: Renderiza la plantilla con la lista de usuarios, roles, 
        filtros y datos de paginación.
    """
    filtros = request.args.to_dict()
    page = filtros.pop("page", 1)
    page = int(page)
    offset = (page - 1) * PER_PAGE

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
    """
    Muestra el formulario para crear un nuevo usuario.

    Returns:
        Response: Renderiza la plantilla con los campos de creación 
        de usuario y los roles disponibles.
    """
    roles = auth.list_roles()
    return render_template("/usuarios/crear.html", roles=roles)


@bp.post("/crear")
@login_required
@has_permission(permiso_code="user_new")
def crear():
    """
    Crea un nuevo usuario en el sistema.

    Valida que los campos requeridos estén completos, que el formato del email sea válido y que no esté registrado previamente. Si las validaciones pasan, el usuario se crea exitosamente.

    Returns:
        Response: Redirección a la lista de usuarios con un mensaje flash.
    """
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
    if len(data["password"]) < 3:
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
    """
    Elimina un usuario del sistema (borrado físico).

    Args:
        user_id (int): ID del usuario a eliminar.

    Returns:
        Response: Redirección a la lista de usuarios con un mensaje flash 
        indicando el resultado.
    """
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
    """
    Muestra el formulario de edición de un usuario existente.

    Args:
        user_id (int): ID del usuario a editar.

    Returns:
        Response: Renderiza la plantilla con los campos del usuario y roles 
        disponibles. Si el usuario no existe, redirige con mensaje de error.
    """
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
    """
    Actualiza los datos de un usuario existente.

    Valida que el formato del email sea correcto y que no esté 
    en uso por otro usuario. Luego guarda los cambios.

    Args:
        user_id (int): ID del usuario a actualizar.

    Returns:
        Response: Redirección a la lista de usuarios con mensaje flash.
    """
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
    """
    Bloquea un usuario específico marcando su atributo "active" como False.

    Ruta protegida que solo puede ejecutar un usuario con permisos de 
    actualización. Si el usuario no existe, muestra un mensaje de error; 
    en caso contrario, actualiza su estado y muestra una confirmación.

    Args:
        user_id (int): ID del usuario a bloquear.

    Returns:
        Response: Redirección a la lista de usuarios con mensaje flash.
    """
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
    """
    Desbloquea un usuario marcando su atributo "active" como True.

    Ruta protegida para usuarios con permisos de actualización.
    Si el usuario no existe, muestra un mensaje de error; de lo contrario, 
    reactiva su cuenta y muestra un mensaje de confirmación.

    Args:
        user_id (int): ID del usuario a desbloquear.

    Returns:
        Response: Redirección a la lista de usuarios con mensaje flash.
    """
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("usuarios.listar_usuarios"))
    user.active = True
    auth.editar_usuario(user_id, active=True)
    flash("Usuario desbloqueado correctamente.", "success")
    return redirect(url_for("usuarios.listar_usuarios"))
