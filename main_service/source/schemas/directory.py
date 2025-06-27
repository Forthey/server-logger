from datetime import datetime

from pydantic import BaseModel


class DirectoryAdd(BaseModel):
    name: str
    path: str
    server_id: id


class Directory(DirectoryAdd):
    id: int
    created_at: datetime


class DirectoryWithEvents(Directory):
    events: list["Event"]
