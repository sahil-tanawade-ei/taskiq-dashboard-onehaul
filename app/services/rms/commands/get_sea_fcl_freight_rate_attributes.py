from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.get_service_mandatory_charges import (
    GetServiceMandatoryCharges,
)
from app.services.charge_codes.schemas.get_service_mandatory_charges import (
    GetServiceMandatoryChargesRequest,
)
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.models.sea_fcl_freight_rate_service import SeaFclFreightRateService
from app.services.rms.models.sea_fcl_freight_rate_version import SeaFclFreightRateVersion
from app.services.rms.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.schemas.get_sea_fcl_freight_rate_attributes import (
    GetSeaFclFreightRateAttributesRequest,
    GetSeaFclFreightRateAttributesResponse,
)
from app.services.rms.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithCharges,
)


class GetSeaFclFreightRateAttributes(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateAttributesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateAttributesResponse:
        query = (
            select(SeaFclFreightRate)
            .options(
                selectinload(SeaFclFreightRate.current_rate_version)
                .selectinload(SeaFclFreightRateVersion.services)
                .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges)
            )
            .where(SeaFclFreightRate.id == self.request_dto.sea_fcl_freight_rate_id)
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rate = result.scalar_one_or_none()

        if not sea_fcl_freight_rate:
            raise AppValidationError(details={'sea_fcl_freight_rate_id': 'Sea FCL Freight Rate not found.'})

        version = sea_fcl_freight_rate.current_rate_version
        if not version:
            raise AppValidationError(details={'version': 'Current version not found for this rate.'})

        response = GetSeaFclFreightRateAttributesResponse.model_validate(
            version,
            context={"trade_type": sea_fcl_freight_rate.trade_type}
        )

        for service in response.services:
            await self._attach_mandatory(service)

        response.state = SeaFclFreightRateState(sea_fcl_freight_rate.state)

        return response

    async def _attach_mandatory(self, service: SeaFclFreightRateServiceReadSummaryWithCharges):
        service.mandatory_charges = await self._get_mandatory_charges(service)

    async def _get_mandatory_charges(self, service: SeaFclFreightRateServiceReadSummaryWithCharges) -> \
            list[TenantChargeCodeSummaryRead]:
        if service.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            applicable_at = ChargeCodeApplicability.AS_FREIGHT
        else:
            applicable_at = service.applicable_at

        request_dto = GetServiceMandatoryChargesRequest.model_validate(
            {
                "data": [{"service_type": ServiceType(service.service_type), "applicable_at": applicable_at}]
            }
        )

        response = await GetServiceMandatoryCharges(request_dto=request_dto, db_session=self.db_session).run()
        charges = response.data[0].charges if response and response.data[0] else []
        return [TenantChargeCodeSummaryRead.model_validate(charge) for charge in charges]
