from sqlalchemy import select, and_, insert
from sqlalchemy.exc import DatabaseError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import SettingsORM, KeywordORM, FileExtensionORM, DirectoryORM
from database.tables.association_tables import KeywordsSettingsORM, ExtensionsSettingsORM
from schemas import SettingsAdd, Settings, SettingsWithMetadata, Directory


class SettingsQueries:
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

                # Проверим наличие ключевых слов в базе данных.
                # Если ключевого слова нет - добавляем его
                # В любом случае в конечном итоге вписываем строку в таблицу keywords_settings
                for keyword in settings.keywords:
                    query = (
                        select(KeywordORM.id)
                        .where(KeywordORM.name == keyword)
                    )
                    keyword_id = (await session.execute(query)).scalar_one_or_none()
                    if keyword_id is None:
                        query = (
                            insert(KeywordORM)
                            .values(name=keyword)
                            .returning(KeywordORM.id)
                        )
                        keyword_id = (await session.execute(query)).scalar_one_or_none()
                        if keyword_id is None:
                            return None

                    query = (
                        insert(KeywordsSettingsORM)
                        .values(
                            settings_id=settings_id,
                            keyword_id=keyword_id
                        )
                    )
                    await session.execute(query)

                # Аналогично делаем для расширений файлов
                for file_extension in settings.file_extensions:
                    query = (
                        select(FileExtensionORM.id)
                        .where(FileExtensionORM.name == file_extension)
                    )
                    file_extension_id = (await session.execute(query)).scalar_one_or_none()
                    if file_extension_id is None:
                        query = (
                            insert(FileExtensionORM)
                            .values(name=file_extension)
                            .returning(FileExtensionORM.id)
                        )
                        file_extension_id = (await session.execute(query)).scalar_one_or_none()
                        if file_extension_id is None:
                            return None

                    query = (
                        insert(ExtensionsSettingsORM)
                        .values(
                            settings_id=settings_id,
                            file_extension_id=file_extension_id
                        )
                    )
                    await session.execute(query)

                await session.commit()
                return settings_id
            except DatabaseError as e:
                print(f"Error trying start tracking directory: {e}")
                return None

    @staticmethod
    async def get_tracking_directories(user_id: int, server_id: int | None, offset: int, limit: int) -> list[
        SettingsWithMetadata]:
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
                .where(SettingsORM.user_id == user_id)
            )

            if server_id is not None:
                query = query.join(SettingsORM.directory).where(DirectoryORM.server_id == server_id)
            else:
                query = query.join(SettingsORM.directory)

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
                print(f"Error trying get tracking directories: {e}")
