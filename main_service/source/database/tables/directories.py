from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base


class DirectoryORM(Base):
    __tablename__ = "directories"

    name: Mapped[str]
    path: Mapped[str]
    server_id: Mapped[int] = mapped_column(ForeignKey("servers.id"))
    created_at: Mapped[CreateDate]

    server: Mapped["ServerORM"] = relationship(back_populates="directories")
    events: Mapped[list["EventORM"]] = relationship(back_populates="directory")
