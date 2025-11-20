from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.charge_codes.schemas.delete_typesense_charge_code import DeleteTypesenseChargeCode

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
        charge_code = await self.charge_code_repo.deactivate_tenant_charge_code(self.request_dto.id)

        if charge_code.utility_charge_code_id:
            try:
                await DeleteTypesenseChargeCode(charge_code_id=charge_code.utility_charge_code_id).run()
            except Exception:
                pass

        return DeactivateTenantChargeCodeResponse(id=charge_code.id, success=True)
