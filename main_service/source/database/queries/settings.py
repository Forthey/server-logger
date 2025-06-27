from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import SettingsORM, KeywordORM, FileExtensionORM
from schemas import SettingsAdd, Settings, SettingsWithMetadata


class SettingsQueries:
    @staticmethod
    async def start_tracking_directory(user_id: int, settings: SettingsAdd) -> int | None:
        return await BasicQueries.insert(SettingsORM, SettingsORM.id, **settings.model_dump(), user_id=user_id)

    @staticmethod
    async def get_tracking_directories(user_id: int, server_id: int | None, offset: int, limit: int) -> list[
        SettingsWithMetadata]:
        async with async_session_factory() as session:
            query = (
                select(SettingsORM)
                .options(selectinload(
                    SettingsORM.keywords,
                    SettingsORM.file_extensions,
                    SettingsORM.directory))
                .offset(offset)
                .limit(limit)
            )

            if server_id is not None:
                query = query.where(and_(
                    SettingsORM.user_id == user_id,
                    SettingsORM.directory.server_id == server_id
                ))
            else:
                query = query.where(SettingsORM.user_id == user_id)

            result = (await session.execute(query)).scalars().all()

            settings = list(map(lambda el: SettingsWithMetadata(
                id=el.id,
                directory_id=el.directory_id,
                user_id=el.user_id,
                keywords=map(lambda keyword: keyword.name, el.keywords),
                file_extensions=map(lambda fe: fe.name, el.file_extensions),
                created_at=el.created_at,
                directory=el.directory
            ), result))

            await session.commit()

            return settings
