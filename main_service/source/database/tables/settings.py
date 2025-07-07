from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base, IntPrimaryKey


class SettingsORM(Base):
    __tablename__ = "settings"

    id: Mapped[IntPrimaryKey]

    directory_id: Mapped[int] = mapped_column(ForeignKey("directories.id", ondelete="CASCADE"))
    user_id: Mapped[int]
    created_at: Mapped[CreateDate]

    directory: Mapped["DirectoryORM"] = relationship(back_populates="settings")
    keywords: Mapped[list["KeywordORM"]] = relationship(secondary="keywords_settings")
    file_extensions: Mapped[list["FileExtensionORM"]] = relationship(secondary="extensions_settings")
    events: Mapped[list["EventORM"]] = relationship()

    __table_args__ = (UniqueConstraint("user_id", "directory_id", name="unique_user_settings"),)
