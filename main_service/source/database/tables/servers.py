from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base


class ServerORM(Base):
    __tablename__ = "servers"

    ip_address: Mapped[str] = mapped_column(unique=True)
    is_active: Mapped[bool]
    created_at: Mapped[CreateDate]

    directories: Mapped[list["DirectoryORM"]] = relationship(back_populates="server")
