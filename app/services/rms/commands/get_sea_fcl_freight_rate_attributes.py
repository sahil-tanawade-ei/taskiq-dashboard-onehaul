from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.rms_enums import (
    SeaFclFreightRateChargeState,
    SeaFclFreightRateServiceState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.models.sea_fcl_freight_rate_service import SeaFclFreightRateService
from app.services.rms.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.schemas.get_sea_fcl_freight_rate_attributes import (
    GetSeaFclFreightRateAttributesRequest,
    GetSeaFclFreightRateAttributesResponse,
    ResponseSeaFclFreightRateService,
    ResponseSeaFclFreightRateServiceCharge,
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
                selectinload(SeaFclFreightRate.current_rate_version),
                selectinload(SeaFclFreightRate.current_rate_services)
                .selectinload(SeaFclFreightRateService.sea_fcl_freight_rate_charges)
            )
            .where(SeaFclFreightRate.id == self.request_dto.sea_fcl_freight_rate_id)
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rate = result.scalar_one_or_none()

        if not sea_fcl_freight_rate:
            raise AppValidationError(details={'sea_fcl_freight_rate_id': 'Sea FCL Freight Rate not found.'})

        version = sea_fcl_freight_rate.current_rate_version
        if version is None:
            raise AppValidationError(details={'version': 'Current version not found for this rate.'})

        services = []
        for service in sea_fcl_freight_rate.current_rate_services:
            if service.state != SeaFclFreightRateServiceState.ACTIVE.value:
                continue

            charges = [
                ResponseSeaFclFreightRateServiceCharge.model_validate(charge)
                for charge in service.sea_fcl_freight_rate_charges or []
                if charge.state == SeaFclFreightRateChargeState.ACTIVE.value
            ]

            services.append(
                ResponseSeaFclFreightRateService.model_validate({**service.to_dict(), "charges": charges or []})
            )

        return GetSeaFclFreightRateAttributesResponse.model_validate(
            {
                "sea_fcl_freight_rate_id": sea_fcl_freight_rate.id,
                "validity_start_date": version.validity_start_date,
                "validity_end_date": version.validity_end_date,
                "validity_basis": version.validity_basis,
                "services": services or None,
                "origin_free_days": version.origin_free_days,
                "destination_free_days": version.destination_free_days
            }
        )
