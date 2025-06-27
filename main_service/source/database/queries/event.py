from database.queries import BasicQueries
from database.tables import EventORM
from schemas import Event, EventAdd


class EventQueries:
    @staticmethod
    async def get_events(directory_id: int, offset: int, limit: int) -> list[Event]:
        return await BasicQueries.select(
            EventORM, Event,
            [EventORM.created_at.desc()],
            offset, limit,
            None,
            EventORM.directory_id == directory_id
        )

    @staticmethod
    async def add_event(event: EventAdd) -> int | None:
        return await BasicQueries.insert(EventORM, EventORM.id, **event.model_dump())
