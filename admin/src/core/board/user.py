from src.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    surname: Mapped[str] = mapped_column(unique=False, nullable=False)
    name: Mapped[str] = mapped_column(unique=False, nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    is_admin: Mapped[bool] = mapped_column(default=False)
    active: Mapped[bool] = mapped_column(default=True)
    role: Mapped[str] = mapped_column(nullable=False, default="public")  # "public", "moderator", "admin"
    
    def __repr__(self) -> str:
        return f"User(id={self.id}, surname={self.surname}, name={self.name}, email={self.email}, is_admin={self.is_admin}, active={self.active})"