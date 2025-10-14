from src.core.database import Base
from sqlalchemy import DateTime, Integer, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.core.auth.user import User
    from src.core.board.sitios import Sitio


class Review(Base):
    __tablename__ = "review"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    calificacion: Mapped[int] = mapped_column(Integer, nullable=False)  # e.g. 1-5
    comentario: Mapped[str] = mapped_column(Text, nullable=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    sitio_id: Mapped[int] = mapped_column(ForeignKey("sitios.id"), nullable=False)
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    # relaciones
    user: Mapped["User"] = relationship("User", back_populates="reviews")
    sitio: Mapped["Sitio"] = relationship("Sitio", back_populates="reviews")

    def __repr__(self) -> str:
        return f"Review(id={self.id}, calificacion={self.calificacion}, user_id={self.user_id}, sitio_id={self.sitio_id})"