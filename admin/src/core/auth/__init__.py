from core.auth.permiso import Permission
from src.core.database import db
from src.core.auth.user import User
from src.core.auth.rol import Role
from src.core.auth.rol_perm import RolePermission
from flask import session
from datetime import datetime, timezone


def list_users(order=None, limit=None, offset=None, **kwargs):
    """
    Devuelve una lista de usuarios aplicando filtros, orden y paginación.

    :param order: Dirección de ordenamiento ('asc' o 'desc').
    :param limit: Cantidad máxima de resultados.
    :param offset: Desplazamiento inicial.
    :param kwargs: Filtros adicionales por campo.
    :return: Lista de objetos User.
    """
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
    """
    Cuenta la cantidad de usuarios que cumplen los filtros dados.

    :param kwargs: Filtros de búsqueda.
    :return: Cantidad de usuarios encontrados.
    """
    return db.session.query(User).filter_by(**kwargs).count()


def create_user(**kwargs):
    """
    Crea un nuevo usuario y lo guarda en la base de datos.

    :param kwargs: Atributos del usuario.
    :return: Objeto User creado.
    """
    user = User(**kwargs)
    db.session.add(user)
    db.session.commit()
    return user


def delete_user(user):
    """
    Elimina un usuario de la base de datos.

    :param user: Objeto User a eliminar.
    """
    db.session.delete(user)
    db.session.commit()


def iniciar_sesion(email, password):
    """
    Verifica las credenciales de un usuario e inicia sesión si son válidas.

    :param email: Correo electrónico del usuario.
    :param password: Contraseña ingresada.
    :return: Objeto User si las credenciales son correctas,
    None en caso contrario.
    """
    user = db.session.query(User).filter_by(email=email).first()
    if user and user.check_password(password):
        return user
    return None


def get_user_by_id(user_id):
    """
    Devuelve un usuario por su ID.

    :param user_id: ID del usuario.
    :return: Objeto User o None si no existe.
    """
    return db.session.query(User).filter_by(id=user_id).first()


def editar_usuario(user_id, **kwargs):
    """
    Edita los campos de un usuario existente.

    :param user_id: ID del usuario.
    :param kwargs: Campos a actualizar.
    :return: Objeto User actualizado.
    """
    user = get_user_by_id(user_id)
    for key, value in kwargs.items():
        setattr(user, key, value)
    db.session.commit()
    return user


def create_rol(name: str):
    """
    Crea un nuevo rol en el sistema.

    :param name: Nombre del rol.
    :return: Objeto Role creado.
    """
    rol = Role(name=name)
    db.session.add(rol)
    db.session.commit()
    return rol


def create_permiso(code: str):
    """
    Crea un nuevo permiso en el sistema.

    :param code: Código identificador del permiso.
    :return: Objeto Permission creado.
    """
    permiso = Permission(code=code)
    db.session.add(permiso)
    db.session.commit()
    return permiso


def asignar_permiso_a_rol(rol: Role, permiso: Permission):
    """
    Asigna un permiso a un rol.

    :param rol: Objeto Role.
    :param permiso: Objeto Permission.
    :return: Objeto RolePermission creado.
    """
    rol_perm = RolePermission(role_id=rol.id, permission_id=permiso.id)
    db.session.add(rol_perm)
    db.session.commit()
    return rol_perm


def list_roles():
    """
    Devuelve todos los roles registrados.

    :return: Lista de objetos Role.
    """
    return db.session.query(Role).all()


def permission(rol_id, permiso_code: str) -> bool:
    """
    Verifica si un rol tiene asignado un permiso determinado.

    :param rol_id: ID del rol.
    :param permiso_code: Código del permiso.
    :return: True si el rol tiene el permiso, False en caso contrario.
    """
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
    """
    Verifica si el usuario actual tiene un permiso específico.

    :param permiso_code: Código del permiso a verificar.
    :return: True si el usuario tiene el permiso, False en caso contrario.
    """
    user = get_user_by_id(session.get("user_id"))
    if not user:
        return False
    if getattr(user, "is_admin", False):
        return True
    return permission(user.role_id, permiso_code)


def obtener_google_user_by_google_id(google_id: str) -> User | None:
    """
    Devuelve un usuario público por su Google ID.

    :param google_id: Google ID del usuario.
    :return: Objeto User o None si no existe.
    """
    return db.session.query(User).filter_by(google_id=google_id).first()


def add_google_user(
    google_id: str, email: str, name: str, surname: str, avatar: str
) -> User:
    """
    Añade un nuevo usuario público con Google ID.

    :param google_id: Google ID del usuario.
    :param email: Correo electrónico del usuario.
    :param name: Nombre del usuario.
    :param surname: Apellido del usuario.
    :param avatar: URL del avatar del usuario.
    :return: Objeto User creado.
    """
    user = User(
        google_id=google_id,
        email=email,
        name=name,
        surname=surname,
        avatar=avatar,
        _password=None,
        is_admin=False,
        active=True,
        role_id=None,
    )
    db.session.add(user)
    db.session.commit()
    return user


def update_google_user(
    user: User, name: str, surname: str, avatar: str
) -> User:
    """
    Actualiza los datos de un usuario público con Google ID.

    :param user: Objeto User a actualizar.
    :param name: Nuevo nombre del usuario.
    :param surname: Nuevo apellido del usuario.
    :param avatar: Nueva URL del avatar del usuario.
    :return: Objeto User actualizado.
    """
    user.name = name or user.name
    if surname is not None:
        user.surname = surname
    user.avatar = avatar or user.avatar
    user.updated_at = datetime.now(timezone.utc)
    db.session.commit()
    return user
