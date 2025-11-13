from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)


class ChargeCodeExists(AsyncBaseCommand):

    def __init__(self, db_session: AsyncSession, code: str):
        super().__init__(db_session)
        self.code = code
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> bool:
        """Return True if a TenantChargeCode with the provided code exists, otherwise False."""
        return await self.charge_code_repo.exists_by_code(self.code)


async def charge_code_exists(db_session: AsyncSession, code: str) -> bool:
    """Convenience helper that runs the command and returns the boolean result."""
    cmd = ChargeCodeExists(db_session=db_session, code=code)
    return await cmd.execute()

