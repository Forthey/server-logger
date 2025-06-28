from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base
from database.tables.association_tables import keywords_settings, extensions_settings


class SettingsORM(Base):
    __tablename__ = "settings"

    directory_id: Mapped[int] = mapped_column(ForeignKey("directories.id"))
    user_id: Mapped[int]
    created_at: Mapped[CreateDate]

    directory: Mapped["DirectoryORM"] = relationship()
    keywords: Mapped[list["KeywordORM"]] = relationship(secondary=keywords_settings)
    file_extensions: Mapped[list["FileExtensionORM"]] = relationship(secondary=extensions_settings)

    __table_args__ = (UniqueConstraint("user_id", "directory_id", name="unique_user_settings"),)
