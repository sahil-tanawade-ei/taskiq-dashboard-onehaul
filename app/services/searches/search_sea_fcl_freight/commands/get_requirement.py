from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand

class GetRequirement(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: dict):
        super().__init__(db_session=db_session, request_dto=request_dto)

    async def execute(self) -> dict:
        pass