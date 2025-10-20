from minio import Minio

minio_client = None

def init_app(app):
    """
    Inicializa el cliente de MinIO usando la configuración del entorno Flask.
    """
    global minio_client
    conf = app.config  # Configuración cargada desde config[env]

    minio_client = Minio(
        conf["MINIO_ENDPOINT"],
        access_key=conf["MINIO_ACCESS_KEY"],
        secret_key=conf["MINIO_SECRET_KEY"],
        secure=conf["MINIO_SECURE"],
    )

    bucket_name = conf["MINIO_BUCKET"]
    # Crea el bucket si no existe
    if not minio_client.bucket_exists(bucket_name):
        minio_client.make_bucket(bucket_name)
        app.logger.info(f"Bucket '{bucket_name}' creado en MinIO.")
    else:
        app.logger.info(f"Bucket '{bucket_name}' ya existe en MinIO.")
