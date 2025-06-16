from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
from app.services.users.models.user import User
from app.services.users.schemas.user_schema import UserCreate


class UserWriters:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def add_user(self, user_input: UserCreate) -> User:
        user_data = user_input.model_dump(exclude={'password'})
        user_data['hashed_password'] = user_input.password
        user = User(**user_data)

        try:
            self.db_session.add(user)
            await self.db_session.commit()
            await self.db_session.refresh(user)
            return user
        except SQLAlchemyError as e:
            await self.db_session.rollback()
            raise e
