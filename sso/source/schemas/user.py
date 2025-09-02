from pydantic import BaseModel

from new_types import StrippedStr, CaseInsensitiveStr


class UserLoginDTO(BaseModel):
    email:      CaseInsensitiveStr
    password:   StrippedStr


class UserAddDTO(UserLoginDTO):
    pass


class UserSecureDTO(BaseModel):
    id:             int
    email:          str
    is_superuser:   bool
    is_active:      bool


class UserInsecureDTO(UserSecureDTO):
    password:   str
