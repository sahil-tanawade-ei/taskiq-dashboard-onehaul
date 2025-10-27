from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.schemas.update_sea_fcl_freight_rate_details_schema import (
    UpdateSeaFclFreightRateDetailRequest,
    UpdateSeaFclFreightRateDetailResponse,
)
from app.constants.enums.rms_enums import RateAdditionMode
from app.services.rms.models.rate_detail import RateDetail
from app.constants.enums.rms_enums import RateDetailState


class UpdateSeaFclFreightRateDetails(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateSeaFclFreightRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self) -> UpdateSeaFclFreightRateDetailResponse:

        delete_all = getattr(self.request_dto, "delete_all_details", False)
        rate_detail_ids = getattr(self.request_dto, "rate_detail_ids", None) or []

        if delete_all:
            stmt = (
                update(RateDetail)
                .where(RateDetail.state == RateDetailState.DRAFT.value).where(
                    RateDetail.rate_addition_mode == RateAdditionMode.BULK_ADD.value)
                .values(state=RateDetailState.INACTIVE.value)
            )
        elif isinstance(rate_detail_ids, (list, tuple)) and len(rate_detail_ids) > 0:
            stmt = (
                update(RateDetail)
                .where(RateDetail.id.in_(rate_detail_ids), RateDetail.state == RateDetailState.DRAFT.value).where(
                    RateDetail.rate_addition_mode == RateAdditionMode.BULK_ADD.value)
                .values(state=RateDetailState.INACTIVE.value)
            )
        else:
            return UpdateSeaFclFreightRateDetailResponse(success=False)

        await self.db_session.execute(stmt)
        await self.db_session.commit()

        return UpdateSeaFclFreightRateDetailResponse(success=True)
