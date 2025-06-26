from datetime import datetime
from typing import Annotated

from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

CreateDate = Annotated[datetime, mapped_column(server_default=text("TIMEZONE('utc', now())"))]
IntPrimaryKey = Annotated[int, mapped_column(primary_key=True, autoincrement=True)]


class Base(DeclarativeBase):
    id: Mapped[IntPrimaryKey]

    def __repr__(self):
        columns = []
        for column in self.__table__.columns.keys():
            columns.append(f"{column}={getattr(self, column)}")

        return f"({self.__class__.__name__})\n\t {",\n\t".join(columns)}"
