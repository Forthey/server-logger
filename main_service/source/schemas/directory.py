from datetime import datetime

from pydantic import BaseModel

from new_types import DirectoryStatusEnum


class DirectoryAdd(BaseModel):
    path: str
    server_id: int


class Directory(DirectoryAdd):
    id: int
    status: DirectoryStatusEnum
    created_at: datetime


class DirectoryUpdate(BaseModel):
    path: str | None = None
