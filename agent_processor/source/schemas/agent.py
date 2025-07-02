from pydantic import BaseModel


class InitialRequestDTO(BaseModel):
    ip: str
    secret_key: str


class SettingsAgentDTO(BaseModel):
    id: int
    directory_id: int
    directory_path: str
    keywords: list[str]
    file_extensions: list[str]
    operation: str


class FileDumpDTO(BaseModel):
    directory_id: int
    filename: str
    begin_line_number: int
    dump: list[str]
