from pydantic import BaseModel


class File(BaseModel):
    name: str
    last_line: int
