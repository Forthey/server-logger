from datetime import datetime

from pydantic import BaseModel

from schemas import Settings


class DirectoryLight(BaseModel):
    id: int
    path: str


class Directory(DirectoryLight):
    settings: dict[int, Settings]
