from datetime import datetime

from pydantic import BaseModel


class SettingsChangeInfo(BaseModel):
    server_id: int


class DirectoryChangeInfo(BaseModel):
    id: int
    path: str
    server_id: int
    created_at: datetime
