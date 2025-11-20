from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import TenantChargeCodeRepository
from app.services.charge_codes.schemas.deativate_tenant_charge_code_schema import (
    DeactivateTenantChargeCodeRequest,
    DeactivateTenantChargeCodeResponse,
)


class DeactivateTenantChargeCode(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: DeactivateTenantChargeCodeRequest):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> DeactivateTenantChargeCodeResponse:
        updated = await self.charge_code_repo.deactivate_tenant_charge_code(self.request_dto.id)

        return DeactivateTenantChargeCodeResponse(id=updated.id, success=True)
