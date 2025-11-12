"""Validaciones y lógica de middleware para el modo mantenimiento del panel
admin.

Este módulo centraliza las comprobaciones que antes estaban en
`middlewares.py` para que el controlador/middleware sólo delegue y se mantenga
consistente el estilo de validación server-side.
"""

from flask import request, render_template, session
from src.core import board, auth


def _flag_mantenimiento_activo():
    """Obtiene el flag de mantenimiento y verifica si está activo.

    Returns:
            Flag | None: La instancia del flag si existe y está activa, si no
            None.
    """
    flag = board.get_flag_by_code("admin_maintenance_mode")
    if not flag or not getattr(flag, "value", False):
        return None
    return flag


def _ruta_permitida_sin_login(app, path: str) -> bool:
    """Indica si la ruta debe quedar excluida del bloqueo por mantenimiento.

    Se permiten:
      - Archivos estáticos
      - favicon
      - prefijos explícitos: /login, /static, /healthcheck

    Args:
            app: Instancia Flask para resolver static_url_path.
            path (str): Ruta del request.

    Returns:
            bool: True si la ruta debe omitirse del bloqueo.
    """
    if path.startswith(app.static_url_path) or path == "/favicon.ico":
        return True
    allowed_prefixes = ("/login", "/static", "/healthcheck")
    return any(path.startswith(p) for p in allowed_prefixes)


def _admin_excepcion(user, path: str) -> bool:
    """Determina si un usuario admin puede pasar en modo mantenimiento.

    Permite acceso sólo a /flags y /logout.

    Args:
            user: Instancia de usuario autenticado.
            path (str): Path actual.

    Returns:
            bool: True si se debe permitir continuar el request.
    """
    if not getattr(user, "is_admin", False):
        return False
    return path.startswith("/flags") or path.startswith("/logout")


def validar_mantenimiento_admin(app):
    """Evalúa si se debe bloquear la request por modo mantenimiento.

    Replica exactamente la lógica previa del middleware embebido:
    1. Verifica flag activo.
    2. Permite rutas exentas (estáticos, favicon, login, healthcheck).
    3. Exige usuario autenticado; si falta, muestra página de mantenimiento.
    4. Si usuario admin accede sólo a /flags o /logout se permite; resto se
    bloquea.
    5. Para usuarios no admin: siempre se muestra página de mantenimiento.

    Args:
            app: Instancia Flask.

    Returns:
            Any | None: Una respuesta (template + status) si se bloquea, o None
            si continúa.
    """
    flag = _flag_mantenimiento_activo()
    if not flag:
        return None  # Flag inactivo: no se bloquea

    path = request.path

    if _ruta_permitida_sin_login(app, path):
        return None

    user_id = session.get("user_id")
    if not user_id:
        return render_template("maintenance.html", flag=flag), 503

    user = auth.get_user_by_id(user_id)
    if not user:
        return render_template("maintenance.html", flag=flag), 503

    if _admin_excepcion(user, path):
        return None

    return render_template("maintenance.html", flag=flag), 503
