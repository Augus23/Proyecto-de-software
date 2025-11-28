from flask import flash, session, redirect, url_for
from functools import wraps
from src.core import auth


def is_authenticated(session):
    """Verifica si hay un usuario autenticado en la sesión.

    Args:
        session: Objeto de sesión de Flask.

    Returns:
        bool: True si existe user_id en la sesión, False en caso contrario.
    """
    return session.get("user_id") is not None


"""Este modulo chequea que la session este autenticado"""


def login_required(f):
    """Decorador que requiere autenticación para acceder a una ruta.

    Verifica que el usuario esté autenticado antes de ejecutar la función.
    Si no lo está, redirige al formulario de login con un mensaje flash.

    Args:
        f: Función de vista (route handler) a proteger.

    Returns:
        function: Función decorada que verifica autenticación.
    """

    @wraps(f)
    def decorated_functions(*args, **kwargs):
        """Función decorada que verifica autenticación antes de ejecutar.

        Args:
            *args: Argumentos posicionales de la función original.
            **kwargs: Argumentos nombrados de la función original.

        Returns:
            Response: Resultado de la función original si está autenticado,
            o redirección al login si no lo está.
        """
        if not is_authenticated(session):
            flash(
                "Por favor, inicie sesión para acceder a esta página.", "error"
            )
            return redirect(url_for("login.formulario"))
        return f(*args, **kwargs)

    return decorated_functions


"""Este modulo recibe un permiso por parametro y verifica si el usuario
tiene acceso a la seccion solicitada, si es superadmin tiene
permiso a todo"""


def has_permission(permiso_code):
    """Decorador que verifica permisos específicos del usuario.

    Valida que el usuario autenticado tenga el permiso especificado para
    acceder a la ruta. Los superadministradores tienen acceso total.

    Args:
        permiso_code (str): Código del permiso requerido.

    Returns:
        function: Decorador que verifica el permiso antes de ejecutar.
    """

    def decorator(f):
        """Decorador interno que recibe la función a proteger.

        Args:
            f: Función de vista (route handler) a proteger.

        Returns:
            function: Función decorada que verifica permisos.
        """

        @wraps(f)
        def decorated_function(*args, **kwargs):
            """Función decorada que verifica permisos antes de ejecutar.

            Obtiene el usuario actual y valida si tiene el permiso requerido.
            Los superadministradores (is_admin=True) tienen acceso automático.

            Args:
                *args: Argumentos posicionales de la función original.
                **kwargs: Argumentos nombrados de la función original.

            Returns:
                Response: Resultado de la función original si tiene permisos,
                o redirección a home con mensaje de error si no los tiene.
            """
            user = auth.get_user_by_id(session.get("user_id"))
            if user.is_admin:
                return f(*args, **kwargs)
            if not auth.permission(user.role_id, permiso_code):
                flash("No tiene permiso.", "error")
                return redirect(url_for("home"))
            return f(*args, **kwargs)

        return decorated_function

    return decorator
