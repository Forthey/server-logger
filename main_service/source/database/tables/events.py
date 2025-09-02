from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base, CreateDate, IntPrimaryKey


class EventORM(Base):
    __tablename__ = "events"

    id: Mapped[IntPrimaryKey]

    settings_id: Mapped[int] = mapped_column(ForeignKey("settings.id", ondelete="CASCADE"))
    filename: Mapped[str]
    keyword: Mapped[str]
    line: Mapped[str]
    line_number: Mapped[int]
    created_at: Mapped[CreateDate]

    settings: Mapped["SettingsORM"] = relationship()
