from pydantic import BaseModel


class UserLoginDTO(BaseModel):
    email: str
    password: str


class UserAddDTO(UserLoginDTO):
    email: str
    password: str


class UserInsecureDTO(UserAddDTO):
    id: int
    is_superuser: bool


class UserSecureDTO(BaseModel):
    id: int
    email: str
    is_superuser: bool
