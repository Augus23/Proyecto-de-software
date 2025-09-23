from sqlalchemy.orm import Session
from core.security_models import Role, Permission, RolePermission
from core.database import db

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
    ensure_role_has("editor", ["user_index", "user_show", "user_new", "user_update"])

def run():
    session = db.session
    seed_security(session)


