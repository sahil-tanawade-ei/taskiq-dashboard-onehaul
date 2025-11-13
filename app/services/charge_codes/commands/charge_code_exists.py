from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)

from app.services.charge_codes.schemas.charge_code_exists_schema import ChargeCodeExistsRequest, \
    ChargeCodeExistsResponse


class ChargeCodeExists(AsyncBaseCommand):

    def __init__(self, db_session: AsyncSession, request_dto: ChargeCodeExistsRequest):
        super().__init__(db_session)
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self) -> ChargeCodeExistsResponse:
        response = await self.charge_code_repo.exists('code', self.request_dto.code)
        return ChargeCodeExistsResponse(exists=response)
