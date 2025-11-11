from core.auth.permiso import Permission
from src.core.database import db
from src.core.auth.user import User
from src.core.auth.rol import Role
from src.core.auth.rol_perm import RolePermission
from flask import session


def list_users(order=None, limit=None, offset=None, **kwargs):
    order_fn = (
        User.inserted_at.asc() if order == "asc" else User.inserted_at.desc()
    )
    query = db.session.query(User).filter_by(**kwargs).order_by(order_fn)
    if limit:
        query = query.limit(limit)
    if offset:
        query = query.offset(offset)
    return query.all()


def count_users_filtrados(**kwargs):
    return db.session.query(User).filter_by(**kwargs).count()


def create_user(**kwargs):
    user = User(**kwargs)
    db.session.add(user)
    db.session.commit()
    return user


def delete_user(user):
    db.session.delete(user)
    db.session.commit()


def iniciar_sesion(email, password):
    user = db.session.query(User).filter_by(email=email).first()
    if user and user.check_password(password):
        return user
    return None


def get_user_by_id(user_id):
    return db.session.query(User).filter_by(id=user_id).first()


def editar_usuario(user_id, **kwargs):
    user = get_user_by_id(user_id)
    for key, value in kwargs.items():
        setattr(user, key, value)
    db.session.commit()
    return user


def create_rol(name: str):
    rol = Role(name=name)
    db.session.add(rol)
    db.session.commit()
    return rol


def create_permiso(code: str):
    permiso = Permission(code=code)
    db.session.add(permiso)
    db.session.commit()
    return permiso


def asignar_permiso_a_rol(rol: Role, permiso: Permission):
    rol_perm = RolePermission(role_id=rol.id, permission_id=permiso.id)
    db.session.add(rol_perm)
    db.session.commit()
    return rol_perm


def list_roles():
    return db.session.query(Role).all()


def permission(rol_id, permiso_code: str) -> bool:
    subq = (
        db.session.query(RolePermission)
        .join(Permission)
        .filter(
            RolePermission.role_id == rol_id, Permission.code == permiso_code
        )
        .exists()
    )
    return db.session.query(subq).scalar()


def has_permission_code(permiso_code):
    user = get_user_by_id(session.get("user_id"))
    if not user:
        return False
    if getattr(user, "is_admin", False):
        return True
    return permission(user.role_id, permiso_code)
