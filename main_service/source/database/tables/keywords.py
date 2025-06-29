from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base, IntPrimaryKey


class KeywordORM(Base):
    __tablename__ = "keywords"

    id: Mapped[IntPrimaryKey]

    name: Mapped[str] = mapped_column(unique=True)
