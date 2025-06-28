from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base, IntPrimaryKey


class FileExtensionORM(Base):
    __tablename__ = "file_extensions"

    id: Mapped[IntPrimaryKey]

    name: Mapped[str] = mapped_column(unique=True)
