from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class KeywordORM(Base):
    __tablename__ = "keywords"

    name: Mapped[str] = mapped_column(unique=True)
