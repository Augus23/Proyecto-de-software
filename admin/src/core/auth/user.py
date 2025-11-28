from src.core.database import Base
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from werkzeug.security import generate_password_hash, check_password_hash

if TYPE_CHECKING:
    from src.core.auth.rol import Role
    from src.core.board.review import Review
    from src.core.board.favorito import Favorito


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    # Campos comunes (siempre presentes)
    name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Campos SOLO para admins (nullable para usuarios públicos)
    surname: Mapped[str | None] = mapped_column(nullable=True)
    _password: Mapped[str | None] = mapped_column(nullable=True)
    is_admin: Mapped[bool] = mapped_column(default=False)
    active: Mapped[bool] = mapped_column(default=True)
    role_id: Mapped[int | None] = mapped_column(
        ForeignKey("roles.id"), nullable=True
    )
    role: Mapped["Role | None"] = relationship(
        "Role", back_populates="users", lazy="joined"
    )

    # Campos SOLO para usuarios públicos (nullable para admins)
    google_id: Mapped[str | None] = mapped_column(
        unique=True, nullable=True, index=True
    )
    avatar: Mapped[str | None] = mapped_column(nullable=True)

    # Relación con reviews hechas por el usuario
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
    )

    # Relación con favoritos del usuario
    favoritos: Mapped[list["Favorito"]] = relationship(
        "Favorito",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
    )

    @property
    def password(self):
        """Obtiene el hash de la contraseña.

        Returns:
            str | None: Hash de la contraseña o None si no tiene.
        """
        return self._password

    @password.setter
    def password(self, raw_password: str):
        """Establece la contraseña generando su hash.

        Args:
            raw_password (str): Contraseña en texto plano.
        """
        self._password = generate_password_hash(
            raw_password, method="pbkdf2:sha256", salt_length=16
        )

    def check_password(self, password: str) -> bool:
        """Verifica si la contraseña coincide con el hash almacenado.

        Args:
            password (str): Contraseña en texto plano a verificar.

        Returns:
            bool: True si la contraseña es correcta, False en caso contrario.
        """
        if not self._password:
            return False
        return check_password_hash(self._password, password)

    def is_public_user(self) -> bool:
        """Verifica si es un usuario público.

        Returns:
            bool: True si tiene google_id (usuario público), False si es admin.
        """
        return self.google_id is not None

    def has_permission(self, permission_name: str) -> bool:
        """Verifica si el usuario tiene un permiso específico.

        Solo los administradores con rol pueden tener permisos.

        Args:
            permission_name (str): Nombre del permiso a verificar.

        Returns:
            bool: True si tiene el permiso, False en caso contrario.
        """
        if not self.role:
            return False
        return any(p.name == permission_name for p in self.role.permissions)

    def __repr__(self) -> str:
        """Representación en string del usuario.

        Returns:
            str: Representación que indica si es usuario público o admin.
        """
        if self.is_public_user():
            return (
                f"User(id={self.id}, name={self.name}, "
                f"email={self.email}, type=public)"
            )
        return (
            f"User(id={self.id}, name={self.name}, "
            f"email={self.email}, role={self.role})"
        )
