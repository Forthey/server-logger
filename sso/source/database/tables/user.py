from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class UserORM(Base):
    __tablename__ = 'users'

    email:          Mapped[str] = mapped_column(unique=True)
    password:       Mapped[str] = mapped_column(nullable=False)
    is_superuser:   Mapped[bool] = mapped_column(default=False)
    is_active:      Mapped[bool] = mapped_column(default=True, server_default="true")
