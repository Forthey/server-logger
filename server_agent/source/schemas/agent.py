from pydantic import BaseModel, RootModel


class InitialRequestDTO(BaseModel):
    ip: str
    secret_key: str


class SettingsAgent(BaseModel):
    id: int
    directory_id: int
    directory_path: str
    keywords: list[str]
    file_extensions: list[str]
    operation: str


class SettingsAgentDTO(BaseModel):
    server_id: int
    data: list[SettingsAgent]


class FileDumpDTO(BaseModel):
    directory_id: int
    filename: str
    begin_line_number: int
    dump: list[str]
