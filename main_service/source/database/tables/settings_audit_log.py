from sqlalchemy.orm import Mapped

from database.base import IntPrimaryKey, Base, CreateDate


class SettingsAuditLog(Base):
    __tablename__ = "settings_audit_log"

    id: Mapped[IntPrimaryKey]

    settings_id: Mapped[int]
    operation: Mapped[str]
    change_time: Mapped[CreateDate]
