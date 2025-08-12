from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location import TenantLocation
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.schemas.get_sea_fcl_freight_rate import (
    GetSeaFclFreightRateRequest,
    GetSeaFclFreightRateResponse,
)


class GetSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateResponse:

        query = select(SeaFclFreightRate).options(
            selectinload(SeaFclFreightRate.movement_via_location),
            selectinload(SeaFclFreightRate.movement_via_location).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.movement_via_location).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.movement_via_location).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.origin_location),
            selectinload(SeaFclFreightRate.origin_location).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.origin_location).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.origin_location).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.pol_location1),
            selectinload(SeaFclFreightRate.pol_location1).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.pol_location1).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.pol_location1).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.pol_location2),
            selectinload(SeaFclFreightRate.pol_location2).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.pol_location2).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.pol_location2).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.pod_location1),
            selectinload(SeaFclFreightRate.pod_location1).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.pod_location1).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.pod_location1).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.pod_location2),
            selectinload(SeaFclFreightRate.pod_location2).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.pod_location2).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.pod_location2).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.destination_location),
            selectinload(SeaFclFreightRate.destination_location).selectinload(TenantLocation.region),
            selectinload(SeaFclFreightRate.destination_location).selectinload(TenantLocation.sub_region),
            selectinload(SeaFclFreightRate.destination_location).selectinload(TenantLocation.country),

            selectinload(SeaFclFreightRate.operator),
            selectinload(SeaFclFreightRate.commodity),
            selectinload(SeaFclFreightRate.container),
            selectinload(SeaFclFreightRate.current_rate_services),
        ).where(
            SeaFclFreightRate.id == self.request_dto.id
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rate = result.scalars().first()

        sea_fcl_freight_rate.services = sea_fcl_freight_rate.current_rate_services

        if sea_fcl_freight_rate is None:
            raise AppValidationError(f"Sea FCL freight rate with id {self.request_dto.id} does not exist.")

        return GetSeaFclFreightRateResponse.model_validate(sea_fcl_freight_rate)
