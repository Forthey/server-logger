from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base, CreateDate, IntPrimaryKey


class EventORM(Base):
    __tablename__ = "events"

    id: Mapped[IntPrimaryKey]

    directory_id: Mapped[int] = mapped_column(ForeignKey("directories.id"))
    filename: Mapped[str]
    line_number: Mapped[int]
    created_at: Mapped[CreateDate]

    directory: Mapped["DirectoryORM"] = relationship(back_populates="events")
