from app.db.transaction import transaction


class BaseCommand:
    async def validate_request(self):
        pass

    async def execute(self):
        await self.validate_request()


from abc import ABC, abstractmethod
from sqlalchemy.ext.asyncio import AsyncSession


class AsyncBaseCommand(ABC):
    def __init__(self, db_session: AsyncSession, with_transaction: bool = True):
        self.db_session = db_session
        self.with_transaction = with_transaction

    async def run(self) -> None:
        if self.with_transaction:
            async with transaction(self.db_session):
                return await self.execute()
        return await self.execute()

    @abstractmethod
    async def execute(self):
        ...
