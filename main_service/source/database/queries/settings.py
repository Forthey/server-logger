from sqlalchemy import select, insert, delete
from sqlalchemy.exc import DatabaseError
from sqlalchemy.orm import selectinload

from database.engine import async_session_factory, AsyncSession
from database.tables import SettingsORM, KeywordORM, FileExtensionORM
from database.tables.association_tables import KeywordsSettingsORM, ExtensionsSettingsORM
from schemas import SettingsAdd, Settings, SettingsUpdate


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
    async def start_tracking_directory(user_id: int, settings: SettingsAdd) -> int | None:
        async with async_session_factory() as session:
            try:
                # Добавляем данные в таблицу settings
                query = (
                    insert(SettingsORM)
                    .values(
                        directory_id=settings.directory_id,
                        user_id=user_id
                    )
                    .returning(SettingsORM.id)
                )

                settings_id = (await session.execute(query)).scalar_one_or_none()
                if settings_id is None:
                    return None

                await SettingsQueries.__add_keywords_or_file_extensions(
                    session=session,
                    orm=KeywordORM, ass_table=KeywordsSettingsORM,
                    settings_id=settings_id,
                    values=settings.keywords
                )

                await SettingsQueries.__add_keywords_or_file_extensions(
                    session=session,
                    orm=FileExtensionORM, ass_table=ExtensionsSettingsORM,
                    settings_id=settings_id,
                    values=settings.file_extensions
                )

                await session.commit()

                return settings_id
            except DatabaseError as e:
                print(f"Error trying start tracking directory: {e}")
                return None

    @staticmethod
    async def get_tracking_directory(user_id: int, directory_id: int) -> Settings | None:
        async with async_session_factory() as session:
            query = (
                select(SettingsORM)
                .where(SettingsORM.directory_id == directory_id)
                .where(SettingsORM.user_id == user_id)
                .options(
                    selectinload(SettingsORM.keywords),
                    selectinload(SettingsORM.file_extensions)
                )
            )

            try:
                result_orm = (await session.execute(query)).scalar_one_or_none()

                result = Settings(
                    id=result_orm.id,
                    directory_id=result_orm.directory_id,
                    user_id=result_orm.user_id,
                    keywords=map(lambda keyword: keyword.name, result_orm.keywords),
                    file_extensions=map(lambda fe: fe.name, result_orm.file_extensions),
                    created_at=result_orm.created_at
                ) if result_orm is not None else None

                await session.commit()
                return result
            except DatabaseError as e:
                print(f"Error trying get tracking directories: {e}")

    @staticmethod
    async def update_tracking_settings(user_id: int, directory_id: int, settings: SettingsUpdate) -> int | None:
        async with async_session_factory() as session:

            query = (
                select(SettingsORM.id)
                .where(SettingsORM.directory_id == directory_id)
                .where(SettingsORM.user_id == user_id)
            )

            try:
                settings_id = (await session.execute(query)).scalar_one_or_none()
                if settings_id is None:
                    return None

                if settings.keywords is not None:
                    # Удаляем старые ключевые слова
                    query = (
                        delete(KeywordsSettingsORM)
                        .where(KeywordsSettingsORM.settings_id == settings_id)
                    )
                    await session.execute(query)

                    # Добавляем новые ключевые слова
                    if not await SettingsQueries.__add_keywords_or_file_extensions(
                            session=session,
                            orm=KeywordORM, ass_table=KeywordsSettingsORM,
                            settings_id=settings_id,
                            values=settings.keywords
                    ):
                        return None

                if settings.file_extensions is not None:
                    # Удаляем старые расширения файлов
                    query = (
                        delete(ExtensionsSettingsORM)
                        .where(ExtensionsSettingsORM.settings_id == settings_id)
                    )
                    await session.execute(query)

                    # Добавляем новые ключевые слова
                    if not await SettingsQueries.__add_keywords_or_file_extensions(
                            session=session,
                            orm=FileExtensionORM, ass_table=ExtensionsSettingsORM,
                            settings_id=settings_id,
                            values=settings.file_extensions
                    ):
                        return None

                await session.commit()
                return settings_id
            except DatabaseError as e:
                print(f"Error trying update tracking directories: {e}")
