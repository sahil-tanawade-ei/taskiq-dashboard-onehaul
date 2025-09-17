from starlette.requests import Request

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionDataFormat, \
    RateDetailSessionState
from app.db.transaction import transaction
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest
from app.services.rms.schemas.get_current_rate_detail_session import GetCurrentRateDetailSessionRequest
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import \
    BulkValidateSeaFclFreightRatesResponse, BulkValidateSeaFclFreightRatesRequest
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter
from app.services.rms.sea_fcl_freight.tasks.bulk_validate_sea_fcl_freight_rates import \
    bulk_validate_sea_fcl_freight_rates_task

router = SeaFclFreightApiRouter()


@router.post("/bulk_validate_sea_fcl_freight_rates", response_model=BulkValidateSeaFclFreightRatesResponse)
async def bulk_validate_sea_fcl_freight_rates(request: Request, request_dto: BulkValidateSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    async with transaction(session=db_session):
        get_request_dto = GetCurrentRateDetailSessionRequest.model_validate(request_dto)

        current_rate_detail_session = await GetCurrentRateDetailSession(
            db_session=db_session, request_dto=get_request_dto
        ).run()

        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": current_rate_detail_session.id,
                "state": RateDetailSessionState.IN_PROGRESS,
                "content": {"data": {"url": request_dto.csv_url}},
            }
        )

        await UpdateRateDetailSession(db_session=db_session, request_dto=update_dto).run()

        bulk_validate_sea_fcl_freight_rates_task.delay(request_dto.to_dict())

        return BulkValidateSeaFclFreightRatesResponse.model_validate(request_dto)
