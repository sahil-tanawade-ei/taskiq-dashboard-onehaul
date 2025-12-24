from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.charge_code_exists import ChargeCodeExists
from app.services.charge_codes.commands.index_typesense_charge_codes import (
    IndexTypeSenseChargeCodes,
)
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.repositories.tenant_charge_code_service_repository import (
    TenantChargeCodeServiceRepository,
)
from app.services.charge_codes.schemas.charge_code_exists_schema import ChargeCodeExistsRequest
from app.services.charge_codes.schemas.create_tenant_charge_code import (
    CreateTenantChargeCodeRequest,
    CreateTenantChargeCodeResponse,
)
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeCreate
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceCreate,
)


class CreateTenantChargeCode(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantChargeCodeRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)
        self.charge_code_service_repo = TenantChargeCodeServiceRepository(db_session=db_session)

    async def execute(self) -> CreateTenantChargeCodeResponse:
        validate_response = await self.validate_charge_code()

        if validate_response and validate_response.exists:
            raise AppValidationError(message=validate_response.message)

        tenant_charge_code_create_dto = TenantChargeCodeCreate.model_validate(
            self.request_dto.to_dict()
        )

        tenant_charge_code = await self.charge_code_repo.create_tenant_charge_code(
            dto=tenant_charge_code_create_dto
        )

        await self.create_tenant_charge_code_services(tenant_charge_code)

        await IndexTypeSenseChargeCodes(db_session=self.db_session, charge_code_id=tenant_charge_code.id).run()

        return CreateTenantChargeCodeResponse.model_validate(tenant_charge_code)

    async def create_tenant_charge_code_services(self, tenant_charge_code) -> None:
        if not self.request_dto.services:
            return

        for service_dto in self.request_dto.services:
            dto = TenantChargeCodeServiceCreate.model_validate(service_dto)
            dto.state = TenantChargeCodeServiceState.ACTIVE
            dto.tenant_charge_code_id = tenant_charge_code.id
            await self.charge_code_service_repo.create_charge_code_service(
                dto=dto
            )

    async def validate_charge_code(self) -> None:
        dto = ChargeCodeExistsRequest(code=self.request_dto.code)

        return await ChargeCodeExists(
            db_session=self.db_session,
            request_dto=dto
        ).run()
