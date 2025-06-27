from datetime import datetime

from pydantic import BaseModel


class ServerAdd(BaseModel):
    ip_address: str
    is_active: bool = True


class Server(ServerAdd):
    created_at: datetime


class ServerWithDirectories(Server):
    directories: list["Directory"]
