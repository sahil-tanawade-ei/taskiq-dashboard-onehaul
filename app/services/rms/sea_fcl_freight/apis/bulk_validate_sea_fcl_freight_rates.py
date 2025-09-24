from starlette.requests import Request

from app.constants.enums.rms_enums import (
    RateDetailSessionState, RateDetailSessionSessionType,
)
from app.db.transaction import transaction
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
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

        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": current_rate_detail_session.id,
                "state": RateDetailSessionState.ACTIVE,
                "content": {"data": {"url": request_dto.csv_url}},
            }
        )

        await UpdateRateDetailSession(db_session=db_session, request_dto=update_dto).run()

        BulkValidateSeaFclFreightRates.delay(request_dto.to_dict())

        return BulkValidateSeaFclFreightRatesResponse.model_validate(request_dto)
