from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.models.tenant_location import TenantLocation
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate import (
    GetSeaFclFreightRateRequest,
    GetSeaFclFreightRateResponse,
)


class GetSeaFclFreightRate(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.sea_fcl_freight_rate_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateResponse:
        query = (
            select(SeaFclFreightRate)
            .options(
                *self._load_tenant_location(SeaFclFreightRate.movement_via_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_leg1_location),
                *self._load_tenant_location(SeaFclFreightRate.origin_main_port),
                *self._load_tenant_location(SeaFclFreightRate.destination_main_port),
                *self._load_tenant_location(SeaFclFreightRate.destination_leg1_location),
                *self._load_tenant_location(SeaFclFreightRate.destination_location),
                selectinload(SeaFclFreightRate.operator),
                selectinload(SeaFclFreightRate.commodity),
                selectinload(SeaFclFreightRate.container),
                selectinload(SeaFclFreightRate.current_rate_services),
            )
            .where(SeaFclFreightRate.id == self.request_dto.id)
        )

        result = await self.db_session.execute(query)
        sea_fcl_freight_rate = result.scalars().first()

        if sea_fcl_freight_rate is None:
            raise AppValidationError(
                f"Sea FCL freight rate with id {self.request_dto.id} does not exist."
            )

        sea_fcl_freight_rate.services = sea_fcl_freight_rate.current_rate_services

        return GetSeaFclFreightRateResponse.model_validate(sea_fcl_freight_rate)

    @staticmethod
    def _load_tenant_location(path):
        return [
            selectinload(path),
            selectinload(path).selectinload(TenantLocation.region),
            selectinload(path).selectinload(TenantLocation.sub_region),
            selectinload(path).selectinload(TenantLocation.country),
        ]
