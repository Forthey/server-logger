from datetime import datetime

from pydantic import BaseModel


class Settings(BaseModel):
    id: int
    keywords: list[str]
    file_extensions: list[str]
    created_at: datetime
