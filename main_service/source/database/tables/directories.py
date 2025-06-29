from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base, IntPrimaryKey


class DirectoryORM(Base):
    __tablename__ = "directories"

    id: Mapped[IntPrimaryKey]

    path: Mapped[str]
    server_id: Mapped[int] = mapped_column(ForeignKey("servers.id"))
    created_at: Mapped[CreateDate]

    server: Mapped["ServerORM"] = relationship(back_populates="directories")
    events: Mapped[list["EventORM"]] = relationship(back_populates="directory")

    __table_args__ = (UniqueConstraint("server_id", "path", name="unique_directories_by_server"),)
