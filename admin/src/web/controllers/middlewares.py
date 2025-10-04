from flask import request, render_template, session, current_app
from src.core import board, auth

def register_middlewares(app):
    @app.before_request
    def check_admin_maintenance():
        # obtener flag; si no existe o está desactivado no bloqueamos nada
        flag = board.get_flag_by_code("admin_maintenance_mode")
        if not flag or not getattr(flag, "value", False):
            return

        path = request.path

        # permitir estáticos, favicon
        if path.startswith(app.static_url_path) or path == "/favicon.ico":
            return

        # permitir login y otros endpoints públicos (IMPORTANTE: tupla, no string)
        allowed_prefixes = ("/login", "/static", "/healthcheck")
        if any(path.startswith(p) for p in allowed_prefixes):
            return

        user_id = session.get("user_id")
        if not user_id:
            return render_template("maintenance.html", message=getattr(flag, "message", None)), 503

        user = auth.get_user_by_id(user_id)
        if not user:
            return render_template("maintenance.html", message=getattr(flag, "message", None)), 503

        # admin puede acceder sólo a /flags (y opcionalmente /logout)
        if getattr(user, "is_admin", False):
            if path.startswith("/flags") or path.startswith("/logout"):
                return

        # resto de usuarios ven la página de mantenimiento
        return render_template("maintenance.html", message=getattr(flag, "message", None)), 503