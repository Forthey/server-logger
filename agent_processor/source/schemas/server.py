from datetime import datetime
from pydantic import BaseModel


class ServerAdd(BaseModel):
    ip_address: str
    is_active: bool = True


class Server(ServerAdd):
    id: int
    created_at: datetime
