from flask import Blueprint,render_template, session, request, redirect, url_for, flash
from src.core import auth

bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')
    
@bp.get('/')
def listar_usuarios(): 
    order = request.args.get('sort', 'asc')
    filtros = {}

    email = request.args.get('email')
    if email:
        filtros['email'] = email

    activo = request.args.get('activo')
    if activo:
        filtros['active'] = (activo.lower() == "true")

    rol = request.args.get('rol')
    if rol:
        filtros['role'] = rol

    usuarios = auth.list_users(order=order, **filtros)
    return render_template('/usuarios/usuarios.html', usuarios=usuarios)
    
@bp.get('/crear')
def crear_usuario_form():
    return render_template('/usuarios/crear_usuario.html')

@bp.post('/crear')
def crear():
    data = request.form
    if auth.list_users(email=data.get('email')):
        flash('El email ya está en uso', 'error')
        return redirect(url_for('usuarios.crear'))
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
    return render_template('/usuarios/editar_usuario.html', user=user)

@bp.post('/editar/usuario/<int:user_id>')
def actualizar(user_id):
    data = request.form.to_dict()
    if "active" in data:
        active_str = data["active"]
        data["active"] = True if active_str == "True" else False
    auth.editar_usuario(user_id, **data)
    flash('Usuario actualizado exitosamente', 'success')
    return redirect(url_for('usuarios.listar_usuarios'))