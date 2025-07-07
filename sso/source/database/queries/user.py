from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from database.engine import async_session_factory
from database.tables import UserORM
from models.hashing import hash_pwd
from schemas import UserAddDTO, UserSecureDTO, UserInsecureDTO


async def get_user(email: str, secure: bool = True) -> UserSecureDTO | UserInsecureDTO | None:
    session: AsyncSession
    async with async_session_factory() as session:
        query = (
            select(UserORM)
            .where(UserORM.email == email)
        )

        try:
            result = (await session.execute(query)).scalar_one_or_none()
        except IntegrityError as err:
            print(f"IntegrityError:\n{err}")
            return None

        try:
            if not result:
                return None
            user: UserSecureDTO | UserInsecureDTO
            if secure:
                user = UserSecureDTO.model_validate(result, from_attributes=True)
            else:
                user = UserInsecureDTO.model_validate(result, from_attributes=True)
            await session.commit()

            return user
        except ValidationError as err:
            print(f"ValidationError for UserDTO:\n{err}")


async def get_users() -> list[UserSecureDTO]:
    session: AsyncSession
    async with async_session_factory() as session:
        users = (await session.scalars(select(UserORM).order_by(UserORM.id))).all()
        
        try:
            return [UserInsecureDTO.model_validate(user, from_attributes=True) for user in users]
        except ValidationError as err:
            print(f"ValidationError for UserDTO:\n{err}")


async def add_user(user: UserAddDTO) -> int | None:
    user = user.model_copy()
    user.password = hash_pwd(user.password)

    session: AsyncSession
    try:
        async with async_session_factory() as session:
            query = (
                insert(UserORM)
                .values(**user.model_dump())
                .returning(UserORM.id)
            )

            user_id = (await session.execute(query)).scalar_one()

            await session.commit()

        return user_id
    except IntegrityError as err:
        print(f"IntegrityError:\n{err}")
        return None


async def change_active_status(id: int):
    session: AsyncSession
    async with async_session_factory() as session:
        user = await session.get(UserORM, id)

        if user is None:
            raise ValueError(f"User {id} not found")
        
        user.is_active = not user.is_active

        session.add(user)
        await session.commit()
