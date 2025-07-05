from datetime import datetime

from pydantic import BaseModel

from schemas.directory import Directory


class SettingsAdd(BaseModel):
    directory_id: int
    keywords: list[str]
    file_extensions: list[str]


class Settings(SettingsAdd):
    id: int
    created_at: datetime


class SettingsWithMetadata(Settings):
    directory: Directory


class SettingsUpdate(BaseModel):
    keywords: list[str] | None = None
    file_extensions: list[str] | None = None
