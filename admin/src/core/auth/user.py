from src.core.database import Base
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from werkzeug.security import generate_password_hash, check_password_hash

if TYPE_CHECKING:
    from src.core.auth.rol import Role
    from src.core.board.review import Review


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    surname: Mapped[str] = mapped_column(unique=False, nullable=False)
    name: Mapped[str] = mapped_column(unique=False, nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    _password: Mapped[str] = mapped_column(nullable=False)
    is_admin: Mapped[bool] = mapped_column(default=False)
    active: Mapped[bool] = mapped_column(default=True)
    # fk a rol:
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), default=1)
    role: Mapped["Role"] = relationship(
        "Role", back_populates="users", lazy="joined"
    )
    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # relación con reviews (usa nombre de clase simple para evitar resolución
    #  prematura)
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
    )

    # Setter que hash la contraseña
    @property
    def password(self):
        return self._password

    @password.setter
    def password(self, raw_password: str):
        self._password = generate_password_hash(
            raw_password, method="pbkdf2:sha256", salt_length=16
        )

    # Método para verificar contraseña
    def check_password(self, password: str) -> bool:
        return check_password_hash(self._password, password)

    def __repr__(self) -> str:
        return f"""User(id={self.id},name={self.name}, email={self.email}
        , role={self.role})"""
