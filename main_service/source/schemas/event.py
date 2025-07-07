from datetime import datetime

from pydantic import BaseModel

from schemas.directory import Directory


class EventAdd(BaseModel):
    settings_id: int
    filename: str
    keyword: str
    line: str
    line_number: int


class Event(EventAdd):
    id: int
    created_at: datetime


class EventWithDirectory(Event):
    directory: Directory