from minio import Minio
from flask import current_app
from datetime import timedelta


class Storage:
    """Cliente de almacenamiento MinIO para Flask.

    Gestiona la conexión con MinIO y proporciona métodos para
    generar URLs de acceso a objetos almacenados.

    Attributes:
        client (Minio | None): Cliente MinIO inicializado.
    """

    def __init__(self, app=None):
        """Inicializa el cliente de almacenamiento.

        Args:
            app (Flask | None): Instancia de la aplicación Flask.
                               Si se proporciona, inicializa inmediatamente.
        """
        self.client = None

        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Inicializa el cliente MinIO con la configuración de Flask.

        Configura la conexión a MinIO usando las credenciales de la app
        y registra la función de generación de URLs en el entorno Jinja.

        Args:
            app (Flask): Instancia de la aplicación Flask.

        Returns:
            Flask: La aplicación Flask con el cliente MinIO configurado.
        """
        self._client = Minio(
            app.config["MINIO_SERVER"],
            access_key=app.config["MINIO_ACCESS_KEY"],
            secret_key=app.config["MINIO_SECRET_KEY"],
            secure=app.config.get("MINIO_SECURE", False),
        )

        app.storage = self._client

        # 🔹 Registramos la función en el entorno Jinja
        app.jinja_env.globals["minio_url"] = self._generate_url

        return app

    def _generate_url(self, path: str) -> str:
        """Genera una URL presignada para acceder a un objeto en MinIO.

        Crea una URL temporal con token de acceso que expira después
        de un tiempo determinado (1 hora por defecto).

        Args:
            path (str): Ruta del objeto en el bucket de MinIO.

        Returns:
            str: URL presignada para acceder al objeto.
        """
        bucket = current_app.config["MINIO_BUCKET"]

        return self._client.presigned_get_object(
            bucket, path, expires=timedelta(hours=1)
        )


storage = Storage()
