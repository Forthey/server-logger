from datetime import datetime

from pydantic import BaseModel


class MessageDTO(BaseModel):
    email: str
    title: str
    body: str

class MessagePoolByEmail(BaseModel):
    pool: list[MessageDTO]
    timeout: datetime
