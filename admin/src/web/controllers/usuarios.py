from flask import Blueprint, render_template, session, request, redirect, url_for, flash
from src.core import auth
from src.core.auth.user import User
from src.core.database import db
from src.core.auth.auth import user_has_permission  # Importa la función de permisos

bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')

@bp.get('/')
def listar_usuarios():
    filtros = request.args.to_dict()
    order = filtros.pop('order', 'asc')
    filtros = {k: v for k, v in filtros.items() if v != ''}
    usuarios = auth.list_users(order, **filtros)
    return render_template('/usuarios/usuarios.html', usuarios=usuarios)

@bp.get('/crear')
def crear_usuario_form():
    return render_template('/usuarios/crear.html')

@bp.post('/crear')
def crear():
    data = request.form
    if auth.list_users(email=data.get('email')):
        flash('El email ya está en uso', 'error')
        return redirect(url_for('usuarios.crear_usuario_form'))
    else:
        auth.create_user(**data)
        flash('Usuario creado exitosamente', 'success')
        return redirect(url_for('usuarios.listar_usuarios'))

@bp.post('/eliminar/<int:user_id>')
def eliminar(user_id):
    user = auth.get_user_by_id(user_id)
    if user:
        auth.delete_user(user)
        flash('Usuario eliminado exitosamente', 'success')
    else:
        flash('Usuario no encontrado', 'error')
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.get('/editar/<int:user_id>')
def editar(user_id):
    user = auth.get_user_by_id(user_id)
    return render_template('/usuarios/editar.html', user=user)

@bp.post('/editar/usuario/<int:user_id>')
def actualizar(user_id):
    data = request.form.to_dict()
    if "active" in data:
        active_str = data["active"]
        data["active"] = True if active_str == "True" else False
    auth.editar_usuario(user_id, **data)
    flash('Usuario actualizado exitosamente', 'success')
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.post('/bloquear/<int:user_id>')
def bloquear_usuario(user_id):
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for('usuarios.listar_usuarios'))
    # Chequea el permiso adecuado
    if not user_has_permission(db.session, session.get("user"), "user_update"):
        flash("No tienes permiso para bloquear usuarios.", "error")
        return redirect(url_for('usuarios.listar_usuarios'))
    user.active = False
    db.session.commit()
    flash("Usuario bloqueado correctamente.", "success")
    return redirect(url_for('usuarios.listar_usuarios'))

@bp.post('/desbloquear/<int:user_id>')
def desbloquear_usuario(user_id):
    user = auth.get_user_by_id(user_id)
    if not user:
        flash("Usuario no encontrado", "error")
        return redirect(url_for('usuarios.listar_usuarios'))
    user.active = True
    db.session.commit()
    flash("Usuario desbloqueado correctamente.", "success")
    return redirect(url_for('usuarios.listar_usuarios'))

