from pydantic import BaseModel


class UserSecureDTO(BaseModel):
    id: int
    email: str
    is_superuser: bool
