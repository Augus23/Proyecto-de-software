from flask import session as flask_session, jsonify
from functools import wraps
from src.core.public_user import get_public_user_by_id


def get_current_public_user():
    """Obtiene el usuario público autenticado desde la sesión.

    Lee public_user_id de la sesión Flask y consulta la DB.

    Returns:
        PublicUser | None: Instancia del usuario
        o None si no hay sesión válida.
    """
    user_id = flask_session.get("public_user_id")

    if not user_id:
        return None
    user = get_public_user_by_id(user_id)
    print(f"[DEBUG] get_current_public_user - user found: {user is not None}")
    return user


def require_public_auth(f):
    """Decorador para rutas que requieren autenticación de usuario público.

    Verifica que haya un public_user_id válido en la sesión.
    Si no, retorna 401.
    El usuario autenticado se pasa como argumento 'current_user' a la función.

    Args:
        f: Función de vista (route handler).

    Returns:
        Decorated function que verifica autenticación antes de ejecutar.
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Función decorada que verifica autenticación de usuario público.

        Obtiene el usuario actual de la sesión y lo inyecta como 'current_user'
        en los kwargs de la función decorada.

        Args:
            *args: Argumentos posicionales de la función original.
            **kwargs: Argumentos nombrados de la función original.

        Returns:
            Response: Resultado de la función decorada o error 401
            si no hay usuario.
        """
        user = get_current_public_user()
        if not user:
            return jsonify({"error": "Autenticacion requerida"}), 401
        # inyectar current_user como kwarg
        return f(*args, current_user=user, **kwargs)

    return decorated_function


def optional_public_auth(f):
    """Decorador para rutas que opcionalmente usan autenticación

    Permite acceso sin autenticación, pero inyecta current_user si hay sesión
    Útil para endpoints públicos que pueden personalizar respuesta

    Args:
        f: Función de vista (route handler).

    Returns:
        Decorated function que inyecta current_user (PublicUser | None).
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Función decorada que inyecta el usuario público si existe.

        Obtiene el usuario actual de la sesión (si existe) y lo inyecta como
        'current_user' en los kwargs de la función decorada.

        Args:
            *args: Argumentos posicionales de la función original.
            **kwargs: Argumentos nombrados de la función original.

        Returns:
            Response: Resultado de la función decorada
            con current_user inyectado.
        """
        user = get_current_public_user()
        # Inyectar current_user (objeto o None)
        return f(*args, current_user=user, **kwargs)

    return decorated_function
