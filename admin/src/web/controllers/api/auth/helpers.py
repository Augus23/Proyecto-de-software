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
    return get_public_user_by_id(user_id)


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
        user = get_current_public_user()
        if not user:
            return jsonify({"error": "Autenticacion requerida"}), 401
        # inyectar current_user como kwarg
        return f(*args, current_user=user, **kwargs)

    return decorated_function
