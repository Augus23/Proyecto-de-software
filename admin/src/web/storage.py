from minio import Minio
from flask import current_app
from datetime import timedelta


class Storage:
    def __init__(self, app=None):
        self.client = None

        if app is not None:
            self.init_app(app)

    def init_app(self, app):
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
        """
        Devuelve la URL pública o presignada de un objeto almacenado en MinIO.
        """
        bucket = current_app.config["MINIO_BUCKET"]

        return self._client.presigned_get_object(
            bucket, path, expires=timedelta(hours=1)
        )


storage = Storage()
