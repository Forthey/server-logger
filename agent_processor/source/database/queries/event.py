from database.queries.basic_queries import BasicQueries
from database.tables import EventORM
from schemas import Event, EventAdd


class EventQueries:
    @staticmethod
    async def add_event(event: EventAdd) -> Event | None:
        return await BasicQueries.insert(EventORM, Event, **event.model_dump())
