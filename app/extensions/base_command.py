class BaseCommand:
    async def validate_request(self):
        pass

    async def execute(self):
        await self.validate_request()


from abc import ABC, abstractmethod
from sqlalchemy.ext.asyncio import AsyncSession

from utility_app.db.engine import get_db_session


class AsyncBaseCommand(ABC):
    async def run(self):
        async with get_db_session() as session:
            return await self.execute(session)

    @abstractmethod
    async def execute(self, db_session: AsyncSession):
        ...
