from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionState
from app.db.transaction import transaction
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import (
    CreateRateDetailSessionRequest,
    CreateRateDetailSessionResponse,
)
from app.services.rms.sea_fcl_freight.commands.review_bulk_sea_fcl_freight_rates import (
    ReviewBulkSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.review_bulk_sea_fcl_freight_rates import (
    ReviewBulkSeaFclFreightRatesRequest,
    ReviewBulkSeaFclFreightRatesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/review_bulk_sea_fcl_freight_rates", response_model=ReviewBulkSeaFclFreightRatesResponse)
async def review_bulk_sea_fcl_freight_rates(request: Request, request_dto: ReviewBulkSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        rate_detail_session = await _create_rate_detail_session(db_session=db_session,
                                                                rate_detail_id=request_dto.rate_detail_id)
        request_dto.rate_detail_session_id = rate_detail_session.id

        request_dto.current_tenant = request.state.current_tenant

        command = ReviewBulkSeaFclFreightRates.delay(request_dto.to_dict())

        # command = await ReviewBulkSeaFclFreightRates(request_dto=request_dto, db_session=db_session).run()

        return ReviewBulkSeaFclFreightRatesResponse(rate_detail_id=request_dto.rate_detail_id)


async def _create_rate_detail_session(db_session: AsyncSession, rate_detail_id: int) -> CreateRateDetailSessionResponse:
    create_dto = CreateRateDetailSessionRequest.model_validate(
        {
            "rate_detail_id": rate_detail_id,
            "session_type": RateDetailSessionSessionType.REVIEW,
            "data_format": "csv",
            "content": {"data": None},
            "state": RateDetailSessionState.IN_PROGRESS,
        }
    )
    return await CreateRateDetailSession(db_session=db_session, request_dto=create_dto).run()
