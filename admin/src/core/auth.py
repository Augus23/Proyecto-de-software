from src.core.security_models import Permission, RolePermission, UserRole

def user_has_permission(session, user, code: str) -> bool:
    # Admin booleano: bypass total
    if user.is_admin:
        return True

    # Usuarios inactivos o bloqueados no tienen permisos
    if not user.active or getattr(user, "is_blocked", False):
        return False

    # Chequear permisos por roles
    q = (session.query(Permission.code)
            .join(RolePermission, Permission.id == RolePermission.permission_id)
            .join(UserRole, RolePermission.role_id == UserRole.role_id)
            .filter(UserRole.user_id == user.id))
    
    return code in {c for (c,) in q.all()}


"""
Para usarla:
from src.core.auth import user_has_permission

def some_view():
    user = session.get(User, user_id)
    if not user_has_permission(session, user, "user_update"):
        abort(403)

"""
