from sqlalchemy import select, insert, delete, and_
from sqlalchemy.exc import DatabaseError
from sqlalchemy.orm import selectinload

from database.engine import async_session_factory, AsyncSession
from database.queries import BasicQueries
from database.tables import SettingsORM, KeywordORM, FileExtensionORM, DirectoryORM
from database.tables.association_tables import KeywordsSettingsORM, ExtensionsSettingsORM
from schemas import SettingsAdd, Settings, SettingsUpdate, SettingsWithMetadata, SettingsLight


class SettingsQueries:
    @staticmethod
    async def __add_keywords_or_file_extensions(
            session: AsyncSession,
            orm: type[KeywordORM | FileExtensionORM],
            ass_table: type[KeywordsSettingsORM | ExtensionsSettingsORM],
            settings_id: int,
            values: list[str],
    ) -> bool:
        for value in values:
            query = (
                select(orm.id)
                .where(orm.name == value)
            )
            value_id = (await session.execute(query)).scalar_one_or_none()
            if value_id is None:
                query = (
                    insert(orm)
                    .values(name=value)
                    .returning(orm.id)
                )
                value_id = (await session.execute(query)).scalar_one_or_none()
                if value_id is None:
                    return False

            if ass_table is KeywordsSettingsORM:
                query = (
                    insert(ass_table)
                    .values(
                        settings_id=settings_id,
                        keyword_id=value_id
                    )
                )
            else:
                query = (
                    insert(ass_table)
                    .values(
                        settings_id=settings_id,
                        file_extension_id=value_id
                    )
                )
            await session.execute(query)
        return True

    @staticmethod
    async def start_tracking_directory(user_id: int, settings: SettingsAdd) -> Settings | None:
        async with async_session_factory() as session:
            try:
                # Добавляем данные в таблицу settings
                query = (
                    insert(SettingsORM)
                    .values(
                        directory_id=settings.directory_id,
                        user_id=user_id
                    )
                    .returning(SettingsORM)
                )

                settings_orm = (await session.execute(query)).scalar_one_or_none()
                if settings_orm is None:
                    return None

                await SettingsQueries.__add_keywords_or_file_extensions(
                    session=session,
                    orm=KeywordORM, ass_table=KeywordsSettingsORM,
                    settings_id=settings_orm.id,
                    values=settings.keywords
                )

                await SettingsQueries.__add_keywords_or_file_extensions(
                    session=session,
                    orm=FileExtensionORM, ass_table=ExtensionsSettingsORM,
                    settings_id=settings_orm.id,
                    values=settings.file_extensions
                )

                added_settings = Settings(
                    id=settings_orm.id,
                    directory_id=settings_orm.directory_id,
                    keywords=settings.keywords,
                    file_extensions=settings.file_extensions,
                    created_at=settings_orm.created_at,
                )

                await session.commit()

                return added_settings
            except DatabaseError as e:
                print(f"Error trying start tracking directory: {e}")
                return None

    @staticmethod
    async def get_tracking_directory(user_id: int, directory_id: int) -> SettingsWithMetadata | None:
        async with async_session_factory() as session:
            query = (
                select(SettingsORM)
                .where(and_(
                    SettingsORM.directory_id == directory_id,
                    SettingsORM.user_id == user_id
                ))
                .options(
                    selectinload(SettingsORM.keywords),
                    selectinload(SettingsORM.file_extensions)
                )
            )

            directory_query = (
                select(DirectoryORM)
                .where(DirectoryORM.id == directory_id)
            )

            try:
                settings_orm = (await session.execute(query)).scalar_one_or_none()
                directory_orm = (await session.execute(directory_query)).scalar_one_or_none()

                result: SettingsWithMetadata | None = None
                if settings_orm is not None and directory_orm is not None:
                    result = SettingsWithMetadata(
                        id=settings_orm.id,
                        directory_id=settings_orm.directory_id,
                        keywords=map(lambda keyword: keyword.name, settings_orm.keywords),
                        file_extensions=map(lambda fe: fe.name, settings_orm.file_extensions),
                        created_at=settings_orm.created_at,
                        path=directory_orm.path,
                        server_id=directory_orm.server_id,
                        status=directory_orm.status
                    )

                await session.commit()
                return result
            except DatabaseError as e:
                print(f"Error trying get tracking directories: {e}")

    @staticmethod
    async def update_tracking_settings(user_id: int, directory_id: int, settings: SettingsUpdate) -> SettingsLight | None:
        async with async_session_factory() as session:

            query = (
                select(SettingsORM)
                .where(and_(
                    SettingsORM.directory_id == directory_id,
                    SettingsORM.user_id == user_id
                ))
            )

            try:
                settings_orm = (await session.execute(query)).scalar_one_or_none()
                if settings_orm is None:
                    return None

                if settings.keywords is not None:
                    # Удаляем старые ключевые слова
                    query = (
                        delete(KeywordsSettingsORM)
                        .where(KeywordsSettingsORM.settings_id == settings_orm.id)
                    )
                    await session.execute(query)

                    # Добавляем новые ключевые слова
                    if not await SettingsQueries.__add_keywords_or_file_extensions(
                            session=session,
                            orm=KeywordORM, ass_table=KeywordsSettingsORM,
                            settings_id=settings_orm.id,
                            values=settings.keywords
                    ):
                        return None

                if settings.file_extensions is not None:
                    # Удаляем старые расширения файлов
                    query = (
                        delete(ExtensionsSettingsORM)
                        .where(ExtensionsSettingsORM.settings_id == settings_orm.id)
                    )
                    await session.execute(query)

                    # Добавляем новые ключевые слова
                    if not await SettingsQueries.__add_keywords_or_file_extensions(
                            session=session,
                            orm=FileExtensionORM, ass_table=ExtensionsSettingsORM,
                            settings_id=settings_orm.id,
                            values=settings.file_extensions
                    ):
                        return None

                updated_settings = SettingsLight.model_validate(settings_orm, from_attributes=True)

                await session.commit()
                return updated_settings
            except DatabaseError as e:
                print(f"Error trying update tracking directories: {e}")

    @staticmethod
    async def stop_tracking_directory(user_id: int, directory_id: int) -> SettingsLight | None:
        return await BasicQueries.delete(SettingsORM, SettingsLight, and_(
            SettingsORM.directory_id == directory_id,
            SettingsORM.user_id == user_id
        ))
