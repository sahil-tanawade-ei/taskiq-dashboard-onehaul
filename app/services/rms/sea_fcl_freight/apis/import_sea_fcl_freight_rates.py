from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionState
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import (
    CreateRateDetailSessionRequest,
    CreateRateDetailSessionResponse,
)
from app.services.rms.schemas.get_current_rate_detail_session import (
    GetCurrentRateDetailSessionRequest,
)
from app.services.rms.sea_fcl_freight.commands.import_sea_fcl_freight_rates import (
    ImportSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.import_sea_fcl_freight_rates_schema import (
    ImportSeaFclFreightRatesRequest,
    ImportSeaFclFreightRatesResponse,
)
from app.services.rms.sea_fcl_freight.sea_fcl_freight_api_router import SeaFclFreightApiRouter

router = SeaFclFreightApiRouter()


@router.post("/import_sea_fcl_freight_rates", response_model=ImportSeaFclFreightRatesResponse)
async def import_sea_fcl_freight_rates(request: Request, request_dto: ImportSeaFclFreightRatesRequest):
    db_session = request.state.db_session

    rate_detail_session = await _create_rate_detail_session(db_session=db_session,
                                                            request_dto=request_dto)

    request_dto.rate_detail_session_id = rate_detail_session.id
    request_dto.stats = rate_detail_session.stats

    ImportSeaFclFreightRates.delay(request_dto.to_dict())

    await db_session.commit()
    return ImportSeaFclFreightRatesResponse.model_validate({})


async def _create_rate_detail_session(request_dto, db_session: AsyncSession,
                                      ) -> CreateRateDetailSessionResponse:
    get_request_dto = GetCurrentRateDetailSessionRequest(rate_detail_id=request_dto.rate_detail_id)
    get_request_dto.session_type = RateDetailSessionSessionType.REVIEW

    current_rate_detail_session = await GetCurrentRateDetailSession(
        db_session=db_session, request_dto=get_request_dto
    ).run()

    csv_url = None

    if current_rate_detail_session and current_rate_detail_session.content.data and current_rate_detail_session.content.data.get(
            'df_csv_url'):
        csv_url = current_rate_detail_session.content.data.get('df_csv_url')

    if not csv_url:
        csv_url = current_rate_detail_session.content.data.get('url')

    create_dto = CreateRateDetailSessionRequest.model_validate(
        {
            "rate_detail_id": request_dto.rate_detail_id,
            "session_type": RateDetailSessionSessionType.IMPORT,
            "data_format": "csv",
            "content": {"data": {"df_csv_url": csv_url, "url": csv_url}},
            "state": RateDetailSessionState.IN_PROGRESS,
            "stats": current_rate_detail_session.stats
        }
    )
    return await CreateRateDetailSession(db_session=db_session, request_dto=create_dto).run()
