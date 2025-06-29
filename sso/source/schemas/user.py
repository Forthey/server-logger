from typing import Annotated

from pydantic import BaseModel

from new_types import CaseInsensitiveStr
from new_types.strings import ValidPassword


class UserLoginDTO(BaseModel):
    email: CaseInsensitiveStr
    password: ValidPassword


class UserAddDTO(UserLoginDTO):
    pass


class UserSecureDTO(BaseModel):
    id: int
    email: str
    is_superuser: bool


class UserInsecureDTO(UserSecureDTO):
    password: str
