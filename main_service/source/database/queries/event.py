from sqlalchemy import select, and_
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import DatabaseError

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import EventORM, SettingsORM, DirectoryORM
from schemas import Event, EventAdd
from schemas.event import EventWithDirectory


class EventQueries:
    @staticmethod
    async def get_events_by_directory(user_id: int, directory_id: int, offset: int, limit: int) -> list[Event]:
        async with async_session_factory() as session:
            query = (
                select(EventORM)
                .join(EventORM.settings)
                .join(SettingsORM.directory)
                .where(and_(
                    SettingsORM.user_id == user_id,
                    DirectoryORM.id == directory_id
                ))
                .order_by(EventORM.created_at.desc())
                .offset(offset)
                .limit(limit)
            )
            try:
                result = (await session.execute(query)).scalars().all()

                events = [Event.model_validate(_, from_attributes=True) for _ in result]

                await session.commit()
                return events
            except DatabaseError as e:
                print(f"Error trying get events: {e}")

    @staticmethod
    async def add_event(event: EventAdd) -> Event | None:
        return await BasicQueries.insert(EventORM, Event, **event.model_dump())
