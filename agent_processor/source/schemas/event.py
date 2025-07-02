from datetime import datetime

from pydantic import BaseModel


class EventAdd(BaseModel):
    settings_id: int
    filename: str
    keyword: str
    line: str
    line_number: int


class Event(EventAdd):
    id: int
    created_at: datetime
