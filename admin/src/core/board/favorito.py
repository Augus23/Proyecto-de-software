from src.core.database import db, Base  # NOQA:F401
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.auth.user import User
    from src.core.board.sitios import Sitio


class Favorito(Base):
    __tablename__ = "favoritos"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    sitio_id: Mapped[int] = mapped_column(
        ForeignKey("sitios.id", ondelete="CASCADE"), nullable=False
    )
    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relaciones
    user: Mapped["User"] = relationship("User", back_populates="favoritos")
    sitio: Mapped["Sitio"] = relationship("Sitio", back_populates="favoritos")

    # Constraint único: un usuario no puede tener el
    # mismo sitio favorito dos veces
    __table_args__ = (
        UniqueConstraint("user_id", "sitio_id", name="unique_user_sitio"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "sitio_id": self.sitio_id,
            "inserted_at": (
                self.inserted_at.isoformat() if self.inserted_at else None
            ),
        }
