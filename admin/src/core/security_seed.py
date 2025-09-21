from sqlalchemy.orm import Session
from src.core.security_models import Role, Permission

def seed_security(session: Session):
    """
    Crea roles y permisos básicos.
    Nota: el admin se maneja con user.is_admin = True,
    por lo que no necesita permisos asignados.
    """

    # Roles base
    roles = ["public", "editor", "admin"]

    # Permisos del módulo usuarios
    permissions = [
        "user_index",       # ver listado de usuarios
        "user_show",        # ver detalle de un usuario
        "user_new",         # crear usuario
        "user_update",      # actualizar usuario (activar/desactivar, bloquear/desbloquear)
        "user_destroy",     # eliminar usuario
        "user_block_exempt" # exención de bloqueo para usuarios especiales (no admins)
    ]

    # Crear roles si no existen
    for r in roles:
        if not session.query(Role).filter_by(name=r).first():
            session.add(Role(name=r))
    session.commit()

    # Crear permisos si no existen
    for p in permissions:
        if not session.query(Permission).filter_by(code=p).first():
            session.add(Permission(code=p))
    session.commit()
