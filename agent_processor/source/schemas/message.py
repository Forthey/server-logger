from pydantic import BaseModel


class MessageDTO(BaseModel):
    email: str
    title: str
    body: str
