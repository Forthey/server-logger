from datetime import datetime
from pydantic import BaseModel


class Directory(BaseModel):
    id: int
    path: str
    server_id: int
    created_at: datetime
