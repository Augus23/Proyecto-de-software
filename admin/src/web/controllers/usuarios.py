from flask import Blueprint,render_template, session, request, redirect, url_for, flash
from src.core import auth

bp = Blueprint('usuarios', __name__, url_prefix='/usuarios')
    
@bp.get('/')
def listar_usuarios(): 
    usuarios = auth.list_users()
    return render_template('usuarios.html',usuarios=usuarios)

@bp.post('/crear')
def crear():
    data = request.form
    if auth.list_users(email=data.get('email')):
        flash('El email ya está en uso', 'error')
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
    if not user:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('usuarios.listar_usuarios'))
    return render_template('editar_usuario.html', user=user)

@bp.post('/editar/usuario/<int:user_id>')
def actualizar(user_id):
    data = request.form
    auth.editar_usuario(user_id, **data)
    flash('Usuario actualizado exitosamente', 'success')
    return redirect(url_for('usuarios.listar_usuarios'))