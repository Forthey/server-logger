from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy import UnaryExpression, ColumnElement, select, insert, update, exists, delete
from sqlalchemy.exc import DatabaseError
from sqlalchemy.orm import QueryableAttribute, selectinload, Mapped

from database.base import Base
from database.engine import async_session_factory


class BasicQueries:
    Table = TypeVar("Table", bound=Base)
    Schema = TypeVar("Schema", bound=BaseModel)
    ReturnType = TypeVar("ReturnType")

    @staticmethod
    async def select(
            table: type[Table], schema: type[Schema],
            ordering: list[UnaryExpression] | None = None,
            offset: int | None = None, limit: int | None = None,
            join: list[QueryableAttribute] | None = None,
            *where: ColumnElement[bool],
            **filters,
    ) -> list[Schema]:
        async with async_session_factory() as session:
            if where is None:
                where = []

            query = (
                select(table)
                .where(*where)
                .filter_by(**filters)
            )

            if join:
                query = query.options(*map(lambda join_el: selectinload(join_el), join))
            if ordering:
                query = query.order_by(*ordering)
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)

            try:
                result = (await session.execute(query)).scalars().all()

                result_schema = [schema.model_validate(_, from_attributes=True) for _ in result]

                await session.commit()
            except DatabaseError as e:
                print(f"Error during database 'select': {e.args[1:]}")
                return []

            return result_schema

    @staticmethod
    async def select_one(table: type[Table], schema: type[Schema], join: list[QueryableAttribute] | None = None,
                         *where: ColumnElement[bool], **filters) -> Schema | None:
        result = await BasicQueries.select(
            table, schema,
            None, None, None,
            join, *where, **filters
        )
        return result[0] if len(result) == 1 else None

    @staticmethod
    async def insert(
            table: type[Table], returning: type[Schema] | Mapped | None = None, **data
    ) -> Table | ReturnType | None:

        async with async_session_factory() as session:
            query = (
                insert(table)
                .values(**data)
            )

            if type[returning] is Mapped:
                query = query.returning(returning)
            elif returning is not None:
                query = query.returning(table)

            try:
                result = (await session.execute(query)).scalar_one_or_none()

                if returning is not None and type[returning] is not Mapped:
                    result = returning.model_validate(result, from_attributes=True)

                await session.commit()
                return result
            except DatabaseError as e:
                print(f"Error during database 'insert': {e.args}")
                return None

    @staticmethod
    async def insert_bulk(table: type[Table], returning: type[Schema] | Mapped | None = None,
                          *data: Schema) -> list[ReturnType] | None:
        async with async_session_factory() as session:
            query = (
                insert(table)
                .values(list(map(lambda el: el.model_dump(), data)))
            )

            if type[returning] is Mapped:
                query = query.returning(returning)
            elif returning is not None:
                query = query.returning(table)

            try:
                result = list((await session.execute(query)).scalars().all())

                if returning is not None and type[returning] is not Mapped:
                    result = [returning.model_validate(_, from_attributes=True) for _ in result]

                await session.commit()
                return result
            except DatabaseError as e:
                print(f"Error during database 'insert': {e.args}")
                return None

    @staticmethod
    async def update(table: type[Table], schema: type[Schema], *where: ColumnElement[bool],
                     **values) -> list[Schema] | None:
        async with async_session_factory() as session:
            query = (
                update(table)
                .where(*where)
                .values(**values)
                .returning(table)
            )

            try:
                result = (await session.execute(query)).scalars().all()

                result_schema = [schema.model_validate(_, from_attributes=True) for _ in result]
                await session.commit()
                return result_schema if len(result) > 0 else None
            except DatabaseError as e:
                print(f"Error during database 'update': {e.args[1:]}")
                return None

    @staticmethod
    async def delete(table: type[Table], schema: type[Schema], *where: ColumnElement[bool]):
        async with async_session_factory() as session:
            query = (
                delete(table)
                .where(*where)
                .returning(table)
            )

            try:
                result = (await session.execute(query)).scalar_one_or_none()

                result_schema = schema.model_validate(result, from_attributes=True) if result else None

                await session.commit()
                return result_schema
            except DatabaseError as e:
                print(f"Error during database 'delete': {e.args[1:]}")
                return None

    @staticmethod
    async def exists(table: type[Table], *where: ColumnElement[bool]) -> bool:
        async with async_session_factory() as session:
            query = (
                select(exists())
                .select_from(table)
                .where(*where)
            )

            try:
                result = (await session.execute(query)).scalar_one()

                await session.commit()
                return result
            except DatabaseError as e:
                print(f"Error during database 'exists': {e.args[1:]}")
                return False
