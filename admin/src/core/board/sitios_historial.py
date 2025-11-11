from src.core.database import Base
from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import mapped_column, Mapped, relationship
from datetime import datetime, timezone


class SiteHistory(Base):
    __tablename__ = "site_history"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sitio_id: Mapped[int] = mapped_column(
        ForeignKey("sitios.id"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    action: Mapped[str] = mapped_column(
        String, nullable=False
    )  # Ej: "Creación", "Edición", "Eliminación", "Cambio de tags", etc.
    details: Mapped[str] = mapped_column(
        String, nullable=True
    )  # Opcional: descripción o datos extra. Ver si dejo o qué hago

    sitio = relationship("Sitio")
    user = relationship("User")

    def __repr__(self) -> str:
        sitio_nombre = self.sitio.nombre if self.sitio else self.sitio_id
        user_email = self.user.email if self.user else self.user_id
        return (
            f"""SiteHistory(id={self.id}, sitio={sitio_nombre}
            , user={user_email}, """
            f"""action={self.action}, timestamp={self.timestamp}
            , details={self.details})"""
        )
