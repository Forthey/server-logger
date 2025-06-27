from typing import TypeVar

from pydantic import BaseModel
from sqlalchemy import UnaryExpression, ColumnElement, select, insert, update, exists
from sqlalchemy.exc import DatabaseError
from sqlalchemy.orm import QueryableAttribute, selectinload, Mapped

from database.base import Base
from database.engine import async_session_factory


class BasicQueries:
    Table = TypeVar("Table", bound=Base)
    Schema = TypeVar("Schema", bound=BaseModel)
    ReturnType = TypeVar("ReturnType")

    @staticmethod
    async def execute_query(query):
        async with async_session_factory() as session:
            try:
                result = (await session.execute(query)).scalars().all()
            except DatabaseError as e:
                print(f"Error during database 'query': {e.args[1:]}")
                return []
            return result

    @staticmethod
    async def execute_query_with_convertion(query, schema: type(BaseModel)):
        result = await BasicQueries.execute_query(query)

        return [schema.model_validate(_, from_attributes=True) for _ in result]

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
            table: type[Table], return_column: Mapped | None = None, **data
    ) -> ReturnType | None:

        async with async_session_factory() as session:
            query = (
                insert(table)
                .values(**data)
            )
            if return_column:
                query = query.returning(return_column)

            try:
                result = (await session.execute(query)).scalar_one_or_none()

                await session.commit()
                return result
            except DatabaseError as e:
                print(f"Error during database 'insert': {e.args}")
                return None

    @staticmethod
    async def insert_multiple(table: type[Table], return_column: Mapped | None = None,
                              *data: Schema) -> list[ReturnType] | None:
        async with async_session_factory() as session:
            try:
                returns: list = []
                for el in data:
                    query = (
                        insert(table)
                        .values(**el.model_dump())
                    )
                    if return_column:
                        query = query.returning(return_column)

                    result = (await session.execute(query)).scalar_one_or_none()
                    if result is None:
                        return None
                    returns.append(result)

                await session.commit()
                return returns
            except DatabaseError as e:
                print(f"Error during database 'insert': {e.args}")
                return None


    @staticmethod
    async def update(table: type[Table], returning: Mapped | Table = Table, *where: ColumnElement[bool],
                     **values) -> bool:
        async with async_session_factory() as session:
            query = (
                update(table)
                .where(*where)
                .values(**values)
                .returning(returning)
            )

            try:
                result = (await session.execute(query)).scalars().all()

                await session.commit()
                return len(result) != 0
            except DatabaseError as e:
                print(f"Error during database 'update': {e.args[1:]}")
                return False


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
