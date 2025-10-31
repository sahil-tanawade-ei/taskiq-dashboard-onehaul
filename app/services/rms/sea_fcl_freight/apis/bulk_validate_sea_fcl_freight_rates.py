from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.rms_enums import (
    RateDetailSessionState, RateDetailSessionSessionType,
)
from app.db.transaction import transaction
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest, \
    CreateRateDetailSessionResponse
from app.services.rms.schemas.get_current_rate_detail_session import (
    GetCurrentRateDetailSessionRequest,
)
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.commands.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/bulk_validate_sea_fcl_freight_rates", response_model=BulkValidateSeaFclFreightRatesResponse)
async def bulk_validate_sea_fcl_freight_rates(request: Request, request_dto: BulkValidateSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    async with transaction(session=db_session):
        get_request_dto = GetCurrentRateDetailSessionRequest.model_validate(request_dto)
        get_request_dto.session_type = RateDetailSessionSessionType.INITIAL

        current_rate_detail_session = await GetCurrentRateDetailSession(
            db_session=db_session, request_dto=get_request_dto
        ).run()

        is_validated = current_rate_detail_session.is_validated if current_rate_detail_session else False

        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": current_rate_detail_session.id,
                "state": RateDetailSessionState.ACTIVE,
                "content": {"data": {"url": request_dto.csv_url}},
                "is_validated": is_validated,
            }
        )

        await UpdateRateDetailSession(db_session=db_session, request_dto=update_dto).run()

        rate_detail_session = await _create_rate_detail_session(db_session=db_session,
                                                                rate_detail_id=request_dto.rate_detail_id)

        request_dto.rate_detail_session_id = rate_detail_session.id

        BulkValidateSeaFclFreightRates.delay(request_dto.to_dict())

        #await BulkValidateSeaFclFreightRates(db_session=db_session, request_dto=request_dto).run()

        return BulkValidateSeaFclFreightRatesResponse.model_validate(request_dto)


async def _create_rate_detail_session(db_session: AsyncSession, rate_detail_id: int) -> CreateRateDetailSessionResponse:
    create_dto = CreateRateDetailSessionRequest.model_validate(
        {
            "rate_detail_id": rate_detail_id,
            "session_type": RateDetailSessionSessionType.VALIDATION,
            "data_format": "csv",
            "content": {"data": None},
            "state": RateDetailSessionState.IN_PROGRESS,
        }
    )
    return await CreateRateDetailSession(db_session=db_session, request_dto=create_dto).run()
