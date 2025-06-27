from datetime import datetime

from pydantic import BaseModel


class EventAdd(BaseModel):
    directory_id: int
    filename: str
    line_number: int


class Event(EventAdd):
    id: int
    created_at: datetime
