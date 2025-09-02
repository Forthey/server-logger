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


class SettingsLight(BaseModel):
    id: int
    directory_id: int
    created_at: datetime


class SettingsWithMetadata(Settings, Directory):
    pass


class SettingsUpdate(BaseModel):
    keywords: list[str] | None = None
    file_extensions: list[str] | None = None
