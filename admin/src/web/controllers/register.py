from src.core import auth
from flask import Blueprint, render_template, request, redirect, url_for, flash
import re


"""
Módulo de registro de usuarios.

Proporciona las rutas necesarias para mostrar el formulario de registro
y procesar el alta de nuevos usuarios en el sistema.  
Se realizan validaciones sobre los datos ingresados, incluyendo el formato
del email y la verificación de duplicados.

"""

bp = Blueprint('register', __name__, url_prefix='/register')

@bp.get('/')
def formulario():
    """
    Muestra el formulario de registro de usuarios.

    Returns:
        Response: Renderiza la plantilla 'register.html' donde el usuario puede
        ingresar sus datos para crear una nueva cuenta.
    """
    return render_template('register.html')

@bp.post('/registrar')
def registrar():
    """
    Procesa el registro de un nuevo usuario.

    Valida que todos los campos requeridos estén completos, que el email
    tenga un formato válido y no esté registrado previamente.  
    Si las validaciones son correctas, crea un nuevo usuario y redirige
    al formulario de inicio de sesión.

    Returns:
        Response: 
            - Redirige a 'login.formulario' si el registro fue exitoso.
            - Redirige a 'register.formulario' mostrando un mensaje de error
            si algún campo es inválido o el registro falla.
    """
    data = request.form
    campos_requeridos = ['name', 'surname', 'email', 'password']
    if not all(data.get(c) for c in campos_requeridos):
        flash('Todos los campos son obligatorios.', 'error')
        return redirect(url_for('register.formulario'))
    if auth.list_users(email=data.get('email')):
        flash('El email ya está en uso', 'error')
        return redirect(url_for('register.formulario'))
    
    if not re.match(r"[^@]+@[^@]+\.[^@]+", data.get('email')):
        flash('El formato del email no es válido.', 'error')
        return redirect(url_for('register.formulario'))
    user = auth.create_user(**data)
    if user:
        flash('Registro exitoso. Puedes iniciar sesión.')
        return redirect(url_for('login.formulario'))
    else:
        flash('Error en el registro. Inténtalo de nuevo.')
        return redirect(url_for('register.formulario'))