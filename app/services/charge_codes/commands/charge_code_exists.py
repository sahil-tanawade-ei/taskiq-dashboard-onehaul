from pyexpat.errors import messages

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.repositories.tenant_charge_code_service_repository import \
    TenantChargeCodeServiceRepository

from app.services.charge_codes.schemas.charge_code_exists_schema import ChargeCodeExistsRequest, \
    ChargeCodeExistsResponse


class ChargeCodeExists(AsyncBaseCommand):

    def __init__(self, db_session: AsyncSession, request_dto: ChargeCodeExistsRequest):
        super().__init__(db_session)
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)
        self.request_dto = request_dto
        self.charge_code_service_repo = TenantChargeCodeServiceRepository(db_session=db_session)

    async def execute(self) -> ChargeCodeExistsResponse:
        code = self.request_dto.code.upper()

        if len(code) > 4:
            exists = True
            message = f"Code length cannot be greater than 4 characters"
            return ChargeCodeExistsResponse(exists=exists, message=message)


        response = await self.charge_code_repo.find_by('code', code)

        exists = False

        message = None

        if response:
            services = await self.charge_code_service_repo.find_multiples({'tenant_charge_code_id': response.id})
            services_string = ', '.join([service.service_type.replace("_", " ").upper() for service in services])
            message = f"A charge with the same abbreviation already exists for {services_string} Service"
            exists = True

        return ChargeCodeExistsResponse(exists=exists, message=message)
