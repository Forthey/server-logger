from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import CreateDate, Base, IntPrimaryKey


class ServerORM(Base):
    __tablename__ = "servers"

    id: Mapped[IntPrimaryKey]

    ip_address: Mapped[str] = mapped_column(unique=True)
    is_active: Mapped[bool]
    created_at: Mapped[CreateDate]

    directories: Mapped[list["DirectoryORM"]] = relationship(back_populates="server", cascade="all, delete-orphan")
