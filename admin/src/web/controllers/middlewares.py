from src.web.controllers.validaciones.validacion_middlewares import (
    validar_mantenimiento_admin,
)


def register_middlewares(app):
    @app.before_request
    def check_admin_maintenance():
        # Delegar toda la validación al módulo centralizado
        return validar_mantenimiento_admin(app)
