from src.core.database import Base
from sqlalchemy import DateTime, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy.ext.associationproxy import association_proxy

if TYPE_CHECKING:
    from src.core.board.tag import Tag
    from src.core.board.sitio_tag import SitioTag
    from src.core.board.imagen import ImageSite
    from src.core.board.review import Review
    from src.core.board.favorito import Favorito


class Sitio(Base):
    __tablename__ = "sitios"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(nullable=False)
    descripcion_breve: Mapped[str] = mapped_column(nullable=False)
    descripcion_completa: Mapped[str] = mapped_column(nullable=False)
    ciudad: Mapped[str] = mapped_column(nullable=False)
    provincia: Mapped[str] = mapped_column(nullable=False)
    latitud: Mapped[float] = mapped_column(Float, nullable=False)
    longitud: Mapped[float] = mapped_column(Float, nullable=False)
    estado_conservacion: Mapped[str] = mapped_column(nullable=False)
    anio_inauguracion: Mapped[int] = mapped_column(nullable=False)
    categoria: Mapped[str] = mapped_column(nullable=False)
    fecha_registro: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    visible: Mapped[bool] = mapped_column(default=False)
    eliminado: Mapped[bool] = mapped_column(default=False)
    visitas: Mapped[int] = mapped_column(default=0, nullable=False)

    # nuevo campo en español
    puntaje_promedio: Mapped[float] = mapped_column(
        "puntaje_promedio", Float, default=0.0, nullable=False
    )

    # Relación hacia la tabla intermedia
    sitio_tags = relationship(
        "SitioTag", back_populates="sitio", cascade="all, delete-orphan"
    )

    imagenes = relationship("ImageSite", back_populates="sitio", cascade="all, delete-orphan", order_by="ImageSite.order")

    # Proxy para acceder directamente a los tags
    tags = association_proxy("sitio_tags", "tag")

    # Relación a reseñas
    reviews: Mapped[list["Review"]] = relationship(
        "Review",
        back_populates="sitio",
        cascade="all, delete-orphan",
        lazy="select",
    )

    favoritos: Mapped[list["Favorito"]] = relationship(
        "Favorito",
        back_populates="sitio",
        cascade="all, delete-orphan",
        lazy="select",
    )

    def __repr__(self) -> str:
        tags_str = (
            ", ".join([tag.nombre for tag in self.tags])
            if self.tags
            else "Sin tags"
        )
        return f"""Sitio(id={self.id}, nombre={self.nombre}, ciudad=
            {self.ciudad}, provincia={self.provincia}, categoria=
            {self.categoria}, visible={self.visible}, tags=[{tags_str}])"""
