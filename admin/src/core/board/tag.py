from src.core.database import Base
from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy.ext.associationproxy import association_proxy

if TYPE_CHECKING:
    from src.core.board.sitios import Sitio
    from src.core.board.sitio_tag import SitioTag


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(unique=True, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    tag_sitios = relationship("SitioTag", back_populates="tag", cascade="all, delete-orphan")
    sitios = association_proxy("tag_sitios", "sitio")

    def __repr__(self) -> str:
        return f"Tag(id={self.id}, nombre={self.nombre}, slug={self.slug})"