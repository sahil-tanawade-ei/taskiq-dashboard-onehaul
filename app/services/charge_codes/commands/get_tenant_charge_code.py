from sqlalchemy import select
from sqlalchemy.orm import selectinload, with_loader_criteria
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.constants.enums.global_enums import MaxPageLimit
from app.constants.enums.tenant_enums import TenantEntityState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.get_charge_code_labels import GetChargeCodeLabels
from app.services.charge_codes.models.tenant_charge_code import TenantChargeCode
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import TenantChargeCodeRepository
from app.services.charge_codes.schemas.get_charge_code_labels_schema import GetChargeCodeConfigsRequest
from app.services.charge_codes.schemas.get_tenant_charge_code_schema import GetTenantChargeCodeRequest, \
    GetTenantChargeCodeResponse
from app.services.tenant.commands.list_tenant_entities import ListTenantEntities
from app.services.tenant.schemas.list_tenant_entities import ListTenantEntitiesRequestDto
from app.services.tenant.schemas.list_tenant_entities import AllowedFilterFields as TenantEntityAllowedFilterFields



class GetTenantChargeCode(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantChargeCodeRequest, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> GetTenantChargeCodeResponse:
        query = (
            select(TenantChargeCode)
            .options(
                selectinload(TenantChargeCode.services),
                selectinload(TenantChargeCode.created_by),
                with_loader_criteria(
                    TenantChargeCodeService,
                    TenantChargeCodeService.state == TenantChargeCodeServiceState.ACTIVE.value
                )
            )
            .where(TenantChargeCode.id == self.request_dto.id)
        )

        data = await self.charge_code_repo.execute_query(query)

        if not data:
            raise AppValidationError(message="Tenant Charge Code not found.")

        response = GetTenantChargeCodeResponse.model_validate(data[0])

        await self.set_charge_code_labels(response)

        if response.tenant_entity_ids:
            await self.add_entities_data(response)

        return response



    async def add_entities_data(self, response) -> None:
        dto = ListTenantEntitiesRequestDto(page_limit=MaxPageLimit.MEDIUM, pagination_data_required=False)

        filters = TenantEntityAllowedFilterFields(id=response.tenant_entity_ids, state=TenantEntityState.ACTIVE)

        dto.filters = filters
        entity_results = await ListTenantEntities(request_dto=dto, db_session=self.db_session).execute()

        response.tenant_entities = entity_results.data

    async def set_charge_code_labels(self, response):
        dto = GetChargeCodeConfigsRequest(charge_unit_calculations=True)
        charge_code_labels = await GetChargeCodeLabels(request_dto=dto, db_session=self.db_session).execute()

        charge_unit_calculations = charge_code_labels.charge_unit_calculations

        if charge_unit_calculations and charge_unit_calculations.get('labels'):
            response.charge_unit_calculation = charge_unit_calculations.get('labels', {}).get(response.default_unit)