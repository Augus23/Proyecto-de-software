from src.core.database import Base
from sqlalchemy import (
    DateTime,
    Integer,
    Text,
    ForeignKey,
    Enum as SQLEnum,
    Boolean,
    CheckConstraint,
    String,
    Index,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING
import enum

if TYPE_CHECKING:
    from src.core.auth.user import User
    from src.core.board.sitios import Sitio


class ReviewStatus(enum.Enum):
    Pendiente = "Pendiente"
    Aprobada = "Aprobada"
    Rechazada = "Rechazada"


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    puntuacion: Mapped[int] = mapped_column(Integer, nullable=False)
    texto: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[ReviewStatus] = mapped_column(
        SQLEnum(ReviewStatus), default=ReviewStatus.Pendiente, nullable=False
    )
    eliminada: Mapped[bool] = mapped_column(Boolean, default=False)
    inserted_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # motivo de rechazo (opcional, max 200 chars)
    motivo_rechazo: Mapped[str] = mapped_column(String(200), nullable=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    sitio_id: Mapped[int] = mapped_column(
        ForeignKey("sitios.id"), nullable=False
    )

    user: Mapped["User"] = relationship(
        "User", back_populates="reviews", lazy="joined"
    )
    sitio: Mapped["Sitio"] = relationship(
        "Sitio", back_populates="reviews", lazy="joined"
    )

    __table_args__ = (
        CheckConstraint(
            "puntuacion >= 1 AND puntuacion <= 5", name="ck_puntuacion_range"
        ),
        # Unicidad lógica: un usuario solo puede tener UNA reseña activa por
        # sitio.
        # Permitimos crear una nueva si la anterior fue eliminada
        # (eliminada=true).
        Index(
            "uq_user_sitio_review_active",
            "user_id",
            "sitio_id",
            unique=True,
            # Permitir crear una nueva reseña si la anterior fue eliminada
            # o fue rechazada. Esto evita que un estado 'Rechazada' bloquee
            # la creación de una reseña nueva por el mismo usuario.
            postgresql_where=text(
                "eliminada = false AND estado != 'Rechazada'"
            ),
        ),
    )

    def __repr__(self) -> str:
        return f"""Review(id={self.id}, user_id={self.user_id}, sitio_id=
        {self.sitio_id}, puntuacion={self.puntuacion}, estado=
        {self.estado.value})"""
