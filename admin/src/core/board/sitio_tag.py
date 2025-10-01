from src.core.database import Base
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.core.board.sitios import Sitio
    from src.core.board.tag import Tag 

class SitioTag(Base):
    __tablename__ = "sitio_tags"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    sitio_id: Mapped[int] = mapped_column(ForeignKey("sitios.id"))
    tag_id: Mapped[int] = mapped_column(ForeignKey("tags.id"))

    sitio = relationship("Sitio", back_populates="sitio_tags")
    tag = relationship("Tag", back_populates="tag_sitios")

    __table_args__ = (
        UniqueConstraint("sitio_id", "tag_id", name="uq_sitio_tag"),
    )
