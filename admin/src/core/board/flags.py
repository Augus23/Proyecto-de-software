from src.core.database import Base
from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.user.user import User


class Flag(Base):
    __tablename__ = "flags"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(
        unique=True, nullable=False
    )  # para el backend
    name: Mapped[str] = mapped_column(nullable=False)  # para mostrar
    description: Mapped[str] = mapped_column(nullable=True)
    value: Mapped[bool] = mapped_column(default=False)
    message: Mapped[str] = mapped_column(nullable=True)
    updated_by_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )
    updated_by: Mapped["User"] = relationship("User")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"""Flag(id={self.id}, name={self.name},
        description={self.description})"""
