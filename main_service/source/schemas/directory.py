from datetime import datetime

from pydantic import BaseModel

from schemas.event import Event


class DirectoryAdd(BaseModel):
    path: str
    server_id: int


class Directory(DirectoryAdd):
    id: int
    created_at: datetime


class DirectoryWithEvents(Directory):
    events: list[Event]
