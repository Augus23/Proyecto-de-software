from flask_sqlalchemy_lite import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text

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
    Reinicia completamente la base de datos eliminando
    y recreando todas las tablas.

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
    from src.core.board.favorito import Favorito  # noqa: F401

    print("Resetting database...")

    # DROP CASCADE manual para PostgreSQL
    with db.engine.connect() as conn:
        # Obtener todas las tablas del schema public
        result = conn.execute(
            text(
                """
            SELECT tablename FROM pg_tables
            WHERE schemaname = 'public'
        """
            )
        )
        tables = [row[0] for row in result]

        # Eliminar cada tabla con CASCADE
        for table in tables:
            print(f"Dropping table: {table}")
            conn.execute(text(f'DROP TABLE IF EXISTS "{table}" CASCADE'))

        conn.commit()

    # Recrear todas las tablas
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
