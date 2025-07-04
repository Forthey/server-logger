from datetime import datetime

from pydantic import BaseModel


class DirectoryAdd(BaseModel):
    path: str
    server_id: int


class Directory(DirectoryAdd):
    id: int
    created_at: datetime


class DirectoryUpdate(BaseModel):
    path: str | None = None
