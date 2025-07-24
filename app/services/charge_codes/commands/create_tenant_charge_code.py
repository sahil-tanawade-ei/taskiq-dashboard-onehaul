from sqlalchemy.ext.asyncio import AsyncSession

from app.db.transaction import transaction
from app.extensions.base_command import BaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import TenantChargeCodeRepository
from app.services.charge_codes.schemas.create_tenant_charge_code import CreateTenantChargeCodeRequest, \
    CreateTenantChargeCodeResponse
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeCreate


class CreateTenantChargeCode(BaseCommand):
    def __init__(self, request_dto: CreateTenantChargeCodeRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        self.tenant_charge_code_repo = TenantChargeCodeRepository(db_session=db_session)
        self.db_session = db_session

    async def execute(self) -> CreateTenantChargeCodeResponse:
        async with transaction(self.db_session):
            tenant_charge_code_create_dto = TenantChargeCodeCreate.model_validate(
                self.request_dto.to_dict()
            )

            tenant_charge_code = await self.tenant_charge_code_repo.create_tenant_charge_code(
                dto=tenant_charge_code_create_dto
            )

            return CreateTenantChargeCodeResponse.model_validate(tenant_charge_code)
