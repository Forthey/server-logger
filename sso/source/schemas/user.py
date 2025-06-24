from typing import Annotated

from pydantic import BaseModel

from new_types import CaseInsensitiveStr


class UserLoginDTO(BaseModel):
    email: CaseInsensitiveStr
    password: str


class UserAddDTO(UserLoginDTO):
    pass


class UserInsecureDTO(UserAddDTO):
    id: int
    is_superuser: bool


class UserSecureDTO(BaseModel):
    id: int
    email: str
    is_superuser: bool
