from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class UserORM(Base):
    __tablename__ = 'users'

    email: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    is_superuser: Mapped[bool] = mapped_column(default=False)