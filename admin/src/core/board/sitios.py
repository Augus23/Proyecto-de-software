from src.core.database import Base
from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone



from src.core.database import Base
from sqlalchemy import DateTime, Float
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone

class Sitio(Base):
    __tablename__ = 'sitios'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(unique=True, nullable=False)
    descripcion_breve: Mapped[str] = mapped_column(nullable=False)
    descripcion_completa: Mapped[str] = mapped_column(nullable=False)
    ciudad: Mapped[str] = mapped_column(nullable=False)
    provincia: Mapped[str] = mapped_column(nullable=False)
    latitud: Mapped[float] = mapped_column(Float, nullable=False)
    longitud: Mapped[float] = mapped_column(Float, nullable=False)
    estado_conservacion: Mapped[str] = mapped_column(nullable=False)  # Bueno, Regular, Malo
    anio_inauguracion: Mapped[int] = mapped_column(nullable=False)
    categoria: Mapped[str] = mapped_column(nullable=False)
    fecha_registro: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    visible: Mapped[bool] = mapped_column(default=False)

    def __repr__(self) -> str:
        return (
            f"Sitio(id={self.id}, nombre={self.nombre}, ciudad={self.ciudad}, "
            f"provincia={self.provincia}, categoria={self.categoria}, visible={self.visible})"
        )