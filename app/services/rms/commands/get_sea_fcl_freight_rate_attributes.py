from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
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

        if version is None:
            raise AppValidationError(details={'version': 'Current version not found for this rate.'})

        return GetSeaFclFreightRateAttributesResponse.model_validate(version, context={
            "trade_type": sea_fcl_freight_rate.trade_type
        })
