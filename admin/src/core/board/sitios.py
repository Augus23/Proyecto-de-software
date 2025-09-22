from src.core.database import Base
from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone



class Sitio(Base):
    __tablename__ = 'sitios'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(unique=False, nullable=False)
    ubicacion: Mapped[str] = mapped_column(unique=False, nullable=False)
    horario: Mapped[str] = mapped_column(unique=False, nullable=False)
    tipo: Mapped[str] = mapped_column(nullable=False)  # "museo", "parque", "monumento", etc.
    entrada: Mapped[bool] = mapped_column(default=True)  # True si es de entrada libre, False si es paga
    precio: Mapped[float] = mapped_column(nullable=True)  # Null si es de entrada libre
    activo: Mapped[bool] = mapped_column(default=True)  # True si el sitio está activo, False si está inactivo
    inserted_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    def __repr__(self) -> str:
        return f"Sitio(id={self.id}, nombre={self.nombre}, tipo={self.tipo}, entrada={'Libre' if self.entrada else 'Paga'})"
