import re
from flask import flash
from src.core import auth


def validar_login(email: str, password: str):
    """
    Valida los datos del formulario de inicio de sesión.

    Args:
        email (str): Correo electrónico ingresado por el usuario.
        password (str): Contraseña ingresada por el usuario.

    Returns:
        dict | None: Devuelve un diccionario con el usuario autenticado si es
        válido.
        Si hay errores, devuelve None y muestra mensajes flash.
    """
    # Campos obligatorios
    if not email or not password:
        flash("Todos los campos son obligatorios.", "error")
        return None

    # Formato del email
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        flash("El formato del email no es válido.", "error")
        return None

    # Longitud mínima de contraseña
    if len(password) < 3:
        flash("La contraseña debe tener al menos 3 caracteres.", "error")
        return None

    # Autenticación del usuario
    user = auth.iniciar_sesion(email, password)
    if not user:
        flash("Credenciales inválidas. Inténtalo de nuevo.", "error")
        return None

    # Verificar si está activo
    if not user.active:
        flash("Tu cuenta está bloqueada. Contacta al administrador.", "error")
        return None

    return {"user": user}
