from sqlalchemy import select
from sqlalchemy.exc import DatabaseError
from sqlalchemy.orm import selectinload, joinedload

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import SettingsORM, DirectoryORM, SettingsAuditLogORM
from schemas import SettingsWithMetadata, Directory, SettingsAuditLog


class SettingsQueries:
    @staticmethod
    async def get_settings(settings_id: int) -> SettingsWithMetadata | None:
        async with async_session_factory() as session:
            query = (
                select(SettingsORM)
                .options(
                    selectinload(SettingsORM.directory),
                    selectinload(SettingsORM.keywords),
                    selectinload(SettingsORM.file_extensions))
                .where(SettingsORM.id == settings_id)
            )

            try:
                result = (await session.execute(query)).scalar_one_or_none()

                if result is not None:
                    settings = SettingsWithMetadata(
                        id=result.id,
                        directory_id=result.directory_id,
                        user_id=result.user_id,
                        keywords=map(lambda keyword: keyword.name, result.keywords),
                        file_extensions=map(lambda fe: fe.name, result.file_extensions),
                        created_at=result.created_at,
                        directory=Directory.model_validate(result.directory, from_attributes=True)
                    )

                await session.commit()
                return settings
            except DatabaseError as e:
                print(f"Error trying get settings: {e}")


    @staticmethod
    async def get_directory_tracking_settings(directory_id: int) -> list[SettingsWithMetadata]:
        async with async_session_factory() as session:
            query = (
                select(SettingsORM)
                .options(
                    joinedload(SettingsORM.directory),
                    selectinload(SettingsORM.keywords),
                    selectinload(SettingsORM.file_extensions))
                .order_by(SettingsORM.created_at.desc())
                .where(SettingsORM.directory_id == directory_id)
                .join(SettingsORM.directory)
            )

            try:
                result = (await session.execute(query)).scalars().all()

                settings: list[SettingsWithMetadata] = list(map(lambda el: SettingsWithMetadata(
                    id=el.id,
                    directory_id=el.directory_id,
                    user_id=el.user_id,
                    keywords=map(lambda keyword: keyword.name, el.keywords),
                    file_extensions=map(lambda fe: fe.name, el.file_extensions),
                    created_at=el.created_at,
                    directory=Directory.model_validate(el.directory, from_attributes=True)
                ), result))

                await session.commit()
                return settings
            except DatabaseError as e:
                print(f"Error trying get directory tracking settings: {e}")

    @staticmethod
    async def get_tracking_directories(server_id: int | None, offset: int, limit: int) -> list[SettingsWithMetadata]:
        async with async_session_factory() as session:
            query = (
                select(SettingsORM)
                .options(
                    joinedload(SettingsORM.directory),
                    selectinload(SettingsORM.keywords),
                    selectinload(SettingsORM.file_extensions)
                )
                .order_by(SettingsORM.created_at.desc())
                .offset(offset)
                .limit(limit)
            )

            if server_id is not None:
                query = query.join(SettingsORM.directory).where(DirectoryORM.server_id == server_id)
            else:
                query = query.join(SettingsORM.directory)

            try:
                result = (await session.execute(query)).scalars().all()

                print(result)

                settings: list[SettingsWithMetadata] = list(map(lambda el: SettingsWithMetadata(
                    id=el.id,
                    directory_id=el.directory_id,
                    user_id=el.user_id,
                    keywords=map(lambda keyword: keyword.name, el.keywords),
                    file_extensions=map(lambda fe: fe.name, el.file_extensions),
                    created_at=el.created_at,
                    directory=Directory.model_validate(el.directory, from_attributes=True)
                ), result))

                await session.commit()
                return settings
            except DatabaseError as e:
                print(f"Error trying get tracking directories: {e}")

    @staticmethod
    async def get_audit_log_dump(last_id: int) -> list[SettingsAuditLog]:
        return await BasicQueries.select(
            SettingsAuditLogORM, SettingsAuditLog,
            [SettingsAuditLogORM.id.asc()],
            None, None, None,
            SettingsAuditLogORM.id > last_id
        )
