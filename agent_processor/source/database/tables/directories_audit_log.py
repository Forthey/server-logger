from sqlalchemy.orm import Mapped

from database.base import IntPrimaryKey, Base, CreateDate


class DirectoryAuditLogORM(Base):
    __tablename__ = "directories_audit_log"

    id: Mapped[IntPrimaryKey]

    directory_id: Mapped[int]
    operation: Mapped[str]
    change_time: Mapped[CreateDate]
