from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base, IntPrimaryKey
from new_types import DirectoryStatusEnum


class DirectoryORM(Base):
    __tablename__ = "directories"

    id: Mapped[IntPrimaryKey]

    path: Mapped[str]
    status: Mapped[int] = mapped_column(server_default=str(DirectoryStatusEnum.UNKNOWN))
    server_id: Mapped[int] = mapped_column(ForeignKey("servers.id", ondelete="CASCADE"))
    created_at: Mapped[CreateDate]

    server: Mapped["ServerORM"] = relationship(back_populates="directories")
    settings: Mapped[list["SettingsORM"]] = relationship(cascade="all, delete-orphan")
    events: Mapped[list["EventORM"]] = relationship(cascade="all, delete-orphan")

    __table_args__ = (UniqueConstraint("server_id", "path", name="unique_directories_by_server"),)
