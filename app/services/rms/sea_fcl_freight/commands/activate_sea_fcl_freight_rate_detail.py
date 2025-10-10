from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.sea_fcl_freight.schemas.activate_sea_fcl_freight_rate_detail_schema import ActivateSeaFclFreightRateDetailRequest, ActivateSeaFclFreightRateDetailResponse


class ActivateSeaFclFreightRateDetail(AsyncBaseCommand):
    def __init__(self, request_dto: ActivateSeaFclFreightRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.detail_repo = RateDetailRepository(db_session=self.db_session)


    async def execute(self) -> ActivateSeaFclFreightRateDetailResponse:
        rate_detail = await self.detail_repo.find_by_id(self.request_dto.id)

        response = await self.detail_repo.mark_as_active(rate_detail)

        return ActivateSeaFclFreightRateDetailResponse.model_validate(response)
