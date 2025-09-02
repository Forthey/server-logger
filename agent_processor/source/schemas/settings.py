from datetime import datetime

from pydantic import BaseModel

from schemas import Directory


class SettingsAdd(BaseModel):
    directory_id: int
    keywords: list[str]
    file_extensions: list[str]


class Settings(SettingsAdd):
    id: int
    user_id: int
    created_at: datetime


class SettingsWithMetadata(Settings):
    directory: Directory


class SettingsChangeInfo(BaseModel):
    server_id: int
