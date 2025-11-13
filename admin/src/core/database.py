from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

db = SQLAlchemy()


def init_app(app):
    """
    Inicializa la extensión SQLAlchemy con la aplicación Flask.

    Descripción:
        Esta función vincula la instancia global de la base de datos `db`
        con la aplicación Flask, permitiendo manejar modelos y sesiones
        dentro del contexto de la app.

    Args:
        app (Flask): Instancia de la aplicación Flask.

    Returns:
        SQLAlchemy: Objeto `db` inicializado y listo para usarse.
    """
    db.init_app(app)
    return db


def reset_db():
    """
    Reinicia completamente la base de datos eliminando y recreando todas las tablas.

    Descripción:
        Esta función importa los modelos necesarios para asegurar su registro
        en la metadata, luego elimina todas las tablas existentes y las vuelve
        a crear desde cero utilizando la metadata del modelo base (`Base`).

    Args:
        None

    Returns:
        None
    """
    from src.core.auth.user import User  # noqa: F401
    from src.core.board.sitios import Sitio  # noqa: F401
    from src.core.board.tag import Tag  # noqa: F401
    from src.core.board.sitio_tag import SitioTag  # noqa: F401
    from src.core.board.imagen import ImageSite  # noqa: F401
    print("Resetting database...")
    Base.metadata.drop_all(bind=db.engine)
    Base.metadata.create_all(bind=db.engine)
    print("Database reset complete.")


class Base(DeclarativeBase):
    """
    Clase base para todos los modelos declarativos de SQLAlchemy.

    Descripción:
        Define la clase base que deben heredar todos los modelos ORM
        del proyecto. Proporciona la metadata necesaria para crear
        y administrar las tablas de la base de datos.

    Args:
        None

    Returns:
        None
    """

    pass
