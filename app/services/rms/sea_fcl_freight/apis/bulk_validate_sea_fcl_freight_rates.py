from starlette.requests import Request

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionDataFormat
from app.db.transaction import transaction
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import \
    BulkValidateSeaFclFreightRatesResponse, BulkValidateSeaFclFreightRatesRequest
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter
from app.services.rms.sea_fcl_freight.tasks.bulk_validate_sea_fcl_freight_rates import \
    bulk_validate_sea_fcl_freight_rates_task

router = SeaFclFreightApiRouter()


@router.post("/bulk_validate_sea_fcl_freight_rates", response_model=BulkValidateSeaFclFreightRatesResponse)
async def bulk_validate_sea_fcl_freight_rates(request: Request, request_dto: BulkValidateSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    async with transaction(db_session=db_session):
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": request_dto.rate_detail_id,
                "session_type": RateDetailSessionSessionType.VALIDATING.value,
                "data_format": RateDetailSessionDataFormat.CSV.value,
                "content": {"data": {"url": request_dto.csv_url}}
            }
        )

        await CreateRateDetailSession(db_session=db_session, request_dto=create_dto).run()
        task = bulk_validate_sea_fcl_freight_rates_task.delay(request_dto.to_dict())

        return BulkValidateSeaFclFreightRatesResponse.model_validate(request_dto)
