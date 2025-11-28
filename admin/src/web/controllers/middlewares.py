from src.web.controllers.validaciones.validacion_middlewares import (
    validar_mantenimiento_admin,
)


def register_middlewares(app):
    """Registra los middlewares de la aplicación Flask.

    Configura funciones que se ejecutan antes de cada request,
    como la verificación del modo mantenimiento para el panel admin.

    Args:
        app: Instancia de la aplicación Flask.
    """

    @app.before_request
    def check_admin_maintenance():
        """Verifica si el modo mantenimiento está activo antes de cada request.

        Se ejecuta antes de procesar cualquier request y valida si el
        panel de administración está en modo mantenimiento. Redirige a
        una página de mantenimiento si está activo, excepto para rutas
        permitidas.

        Returns:
            Response | None: Respuesta de redirección si está en mantenimiento,
            None para continuar con el request normal.
        """
        # Delegar toda la validación al módulo centralizado
        return validar_mantenimiento_admin(app)
