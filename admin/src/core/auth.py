from sqlalchemy.orm import Session
from src.core.security_models import Permission, RolePermission
from src.core.board.user import User

def user_has_permission(session: Session, user: User, code: str) -> bool:
    # Admin booleano: bypass total
    if user.is_admin:
        return True

    # Usuarios inactivos o bloqueados no tienen permisos
    if not user.active or user.is_blocked:
        return False

    # Chequear permisos por roles
    q = (session.query(Permission.code)
            .join(RolePermission, Permission.id == RolePermission.permission_id)
            .join(RolePermission, RolePermission.permission_id == Permission.id)
            .filter(RolePermission.role_id == user.role_id))
    
    return code in {c for (c,) in q.all()}


"""
Para usarla:
from src.core.auth import user_has_permission

def some_view():
    user = session.get(User, user_id)
    if not user_has_permission(session, user, "user_update"):
        abort(403)

"""
