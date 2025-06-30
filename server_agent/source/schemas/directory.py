from datetime import datetime

from pydantic import BaseModel

from schemas import Settings


class Directory(BaseModel):
    id: int
    path: str

    settings: list[Settings]