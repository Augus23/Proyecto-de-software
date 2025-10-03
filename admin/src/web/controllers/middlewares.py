from flask import request, render_template, session
from src.core import board

def register_middlewares(app):
    @app.before_request
    def check_admin_maintenance():
        # Rutas permitidas durante mantenimiento
        allowed_paths = ["/login", "/flags"]

        flag = board.get_flag_by_name("admin_maintenance_mode")
        if not flag or not flag.value:
            return  # Modo mantenimiento desactivado

        user_id = session.get("user_id")
        user = board.get_user_by_id(user_id) if user_id else None

        # Si la ruta NO está permitida
        if not any(request.path.startswith(path) for path in allowed_paths):
            return render_template("maintenance.html", message=flag.message), 503

        # Si es login
        if request.path.startswith("/login"):
            # Permitir login solo si no hay usuario logueado o si es admin
            if user and not user.is_admin:
                return render_template("maintenance.html", message=flag.message), 503

        # Si es /flags, permitir solo admin
        if request.path.startswith("/flags"):
            if not user or not user.is_admin:
                return render_template("maintenance.html", message=flag.message), 503
