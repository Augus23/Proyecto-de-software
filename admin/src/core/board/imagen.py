from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime, func, ForeignKey
from datetime import datetime, timezone


class ImageSite(Base):
    __tablename__ = "image_sites"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[str] = mapped_column(nullable=True)
    order: Mapped[int] = mapped_column(nullable=False, default=0)
    portrait: Mapped[bool] = mapped_column(nullable=False, default=False)
    sitio_id: Mapped[int] = mapped_column(
        ForeignKey("sitios.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    sitio = relationship("Sitio", back_populates="imagenes")
