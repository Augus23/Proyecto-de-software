from src.core.auth.user import User


def get_or_create_public_user(
    google_id: str,
    email: str,
    name: str | None = None,
    avatar: str | None = None,
):
    """Crea o actualiza un usuario público desde Google OAuth."""
    from src.core.database import db
    from datetime import datetime, timezone

    user = db.session.query(User).filter_by(google_id=google_id).first()

    if not user:
        # Crear nuevo usuario público
        user = User(
            google_id=google_id,
            email=email,
            name=name or email.split("@")[0],
            avatar=avatar,
            # Campos de admin en NULL
            surname=None,
            _password=None,
            is_admin=False,
            active=True,
            role_id=None,
        )
        db.session.add(user)
    else:
        # Actualizar datos
        user.name = name or user.name
        user.avatar = avatar
        user.updated_at = datetime.now(timezone.utc)

    db.session.commit()
    return user


def get_public_user_by_id(user_id: int):
    """Obtiene un usuario público por ID."""
    from src.core.database import db

    user = db.session.query(User).filter_by(id=user_id).first()
    # Verificar que sea público
    if user and user.is_public_user():
        return user
    return None
