from src.core.database import db, Base  # NOQA:F401
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship


class Favorito(Base):
    __tablename__ = "favoritos"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sitio_id = Column(Integer, ForeignKey("sitios.id"), nullable=False)
    inserted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relaciones
    user = relationship("User", backref="favoritos")
    sitio = relationship("Sitio", backref="favoritos")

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
