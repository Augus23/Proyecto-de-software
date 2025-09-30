from sqlalchemy.orm import Session
from src.core.security_models import Role, Permission, RolePermission
from src.core.database import db
from src.core import auth 
from src.core import board
from datetime import datetime, timezone

def seed_security(session: Session):
    """
    Crea roles y permisos básicos.
    Nota: el admin se maneja con user.is_admin = True,
    por lo que no necesita permisos asignados.
    """

    # Roles base
    roles = ["editor", "administrador"]
    #crear roles
    for r in roles:
        if not session.query(Role).filter_by(name=r).first():
            session.add(Role(name=r))
    session.commit()

    # Permisos del módulo usuarios
    permissions = [
        "user_index",       # ver listado de usuarios
        "user_show",        # ver detalle de un usuario
        "user_new",         # crear usuario
        "user_update",      # actualizar usuario (activar/desactivar, bloquear/desbloquear)
        "user_destroy",     # eliminar usuario
    ]
    # Crear permisos si no existen
    for p in permissions:
        if not session.query(Permission).filter_by(code=p).first():
            session.add(Permission(code=p))
    session.commit()

    # Helper: asignar permisos a un rol (chequear si lo dejo así, para no repetir o lo cambio)
    def ensure_role_has(role_name: str, codes: list[str]):
        role = session.query(Role).filter_by(name=role_name).first()
        for c in codes:
            perm = session.query(Permission).filter_by(code=c).first()
            exists = session.query(RolePermission).filter_by(
                role_id=role.id, permission_id=perm.id
            ).first()
            if not exists:
                session.add(RolePermission(role_id=role.id, permission_id=perm.id))
        session.commit()

    # - 'administrador' tiene todos los permisos del módulo
    ensure_role_has("administrador", permissions)

    # - 'editor' con permisos de lectura/alta/edición
    ensure_role_has("editor", ["user_index", "user_show"])

def run():
    session = db.session
    seed_security(session)

    # Busca los roles recién creados
    editor_role = session.query(Role).filter_by(name="editor").first()
    admin_role = session.query(Role).filter_by(name="administrador").first()

    # Crea usuarios, usando role_id
    user1 = auth.create_user(surname="Doe", name="John", email="example@a.com", password="123")
    user2 = auth.create_user(surname="Roe", name="Jane", email="example2@a.com", password="123", role_id=editor_role.id)
    user3 = auth.create_user(surname="Moe", name="Jim", email="example3@a.com", password="123", role_id=admin_role.id)
    user4 = auth.create_user(surname="Smith", name="Will", email="example4@a.com", password="123", is_admin=True)

    sitio1 = board.create_sitio(
        nombre="Casa Rosada",
        descripcion_breve="Sede del Gobierno argentino.",
        descripcion_completa="La Casa Rosada es la sede del Poder Ejecutivo Nacional y uno de los edificios más emblemáticos de Buenos Aires.",
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6083,
        longitud=-58.3700,
        estado_conservacion="Bueno",
        anio_inauguracion=1898,
        categoria="Edificio histórico",
        fecha_registro=datetime.now(timezone.utc),
        visible=True
    )

    sitio2 = board.create_sitio(
        nombre="Obelisco",
        descripcion_breve="Símbolo de la Ciudad de Buenos Aires.",
        descripcion_completa="El Obelisco es un monumento histórico erigido en 1936 en conmemoración del cuarto centenario de la primera fundación de la ciudad.",
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6037,
        longitud=-58.3816,
        estado_conservacion="Regular",
        anio_inauguracion=1936,
        categoria="Monumento",
        fecha_registro=datetime.now(timezone.utc),
        visible=True
    )

    sitio3 = board.create_sitio(
        nombre="Teatro Colón",
        descripcion_breve="Principal teatro de ópera de Argentina.",
        descripcion_completa="El Teatro Colón es considerado uno de los mejores teatros de ópera del mundo, inaugurado en 1908 y ubicado en el centro de Buenos Aires.",
        ciudad="Buenos Aires",
        provincia="Buenos Aires",
        latitud=-34.6019,
        longitud=-58.3831,
        estado_conservacion="Bueno",
        anio_inauguracion=1908,
        categoria="Teatro",
        fecha_registro=datetime.now(timezone.utc),
        visible=False
    )

    tag1 = board.create_tag(nombre="Histórico", slug="historico")
    tag2 = board.create_tag(nombre="Cultural", slug="cultural")
    tag3 = board.create_tag(nombre="Arquitectura",slug="arquitectura")
