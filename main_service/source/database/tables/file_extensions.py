from sqlalchemy.orm import Mapped, mapped_column

from database.base import Base


class FileExtensionORM(Base):
    __tablename__ = "file_extensions"

    name: Mapped[str] = mapped_column(unique=True)
