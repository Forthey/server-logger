from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, relationship, mapped_column

from database.base import Base


class KeywordsSettingsORM(Base):
    __tablename__ = 'keywords_settings'

    keyword_id: Mapped[int] = mapped_column(ForeignKey("keywords.id", ondelete="CASCADE"), primary_key=True)
    settings_id: Mapped[int] = mapped_column(ForeignKey("settings.id", ondelete="CASCADE"), primary_key=True)


class ExtensionsSettingsORM(Base):
    __tablename__ = 'extensions_settings'

    file_extension_id: Mapped[int] = mapped_column(ForeignKey("file_extensions.id", ondelete="CASCADE"), primary_key=True)
    settings_id: Mapped[int] = mapped_column(ForeignKey("settings.id", ondelete="CASCADE"), primary_key=True)