from sqlalchemy import ForeignKey, Table, Integer, Column

from database.base import Base

keywords_settings = Table(
    "keywords_settings",
    Base.metadata,
    Column("keyword_id", Integer, ForeignKey("keywords.id"), primary_key=True),
    Column("settings_id", Integer, ForeignKey("settings.id"), primary_key=True),
)

extensions_settings = Table(
    "extensions_settings",
    Base.metadata,
    Column("file_extension_id", Integer, ForeignKey("file_extensions.id"), primary_key=True),
    Column("settings_id", Integer, ForeignKey("settings.id"), primary_key=True),
)
