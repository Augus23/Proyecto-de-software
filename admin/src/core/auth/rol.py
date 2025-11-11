from src.core.database import Base
from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import relationship

if TYPE_CHECKING:
    from src.core.auth.user import User


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(
        unique=True, nullable=False
    )  # ej: 'admin','editor','public'
    users: Mapped[list["User"]] = relationship("User", back_populates="role")
