from datetime import datetime

from pydantic import BaseModel


class SettingsAdd(BaseModel):
    directory_id: int
    user_id: int
    keywords: list[str]
    file_extensions: list[str]


class Settings(SettingsAdd):
    created_at: datetime


class SettingsWithMetadata(Settings):
    directory: "Directory"
