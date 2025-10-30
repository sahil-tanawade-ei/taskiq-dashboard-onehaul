from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import RateDetailSessionState, RateDetailSessionSessionType
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest, \
    CreateRateDetailSessionResponse
from app.services.rms.schemas.get_current_rate_detail_session import GetCurrentRateDetailSessionRequest
from app.services.rms.schemas.rate_detail_session import RateDetailSessionStats
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.commands.bulk_validate_sea_fcl_freight_rates import BulkValidateSeaFclFreightRates
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import \
    BulkValidateSeaFclFreightRatesRequest
from app.services.rms.sea_fcl_freight.schemas.save_rate_details_schema import SaveRateDetailsRequest, \
    SaveRateDetailsResponse


class SaveRateDetail(AsyncBaseCommand):
    def __init__(self, request_dto: SaveRateDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self) -> SaveRateDetailsResponse:
        if self.request_dto.csv_url:
            get_request_dto = GetCurrentRateDetailSessionRequest(rate_detail_id=self.request_dto.rate_detail_id)

            current_rate_detail_session = await GetCurrentRateDetailSession(
                db_session=self.db_session, request_dto=get_request_dto
            ).run()

            if current_rate_detail_session.session_type == RateDetailSessionSessionType.INITIAL.value:
                read_file = ReadFile(self.request_dto.csv_url)

                data = read_file.read_csv()
                total_records = len(data)

                current_rate_detail_session.stats = RateDetailSessionStats(total_records=total_records).to_dict()
                current_rate_detail_session.state = RateDetailSessionState.ACTIVE.value

            if current_rate_detail_session.session_type == RateDetailSessionSessionType.VALIDATION.value:
                current_rate_detail_session.state = RateDetailSessionState.IN_PROGRESS.value

            rate_detail_session = await self._create_rate_detail_session(current_rate_detail_session)

            if current_rate_detail_session.session_type == RateDetailSessionSessionType.VALIDATION.value:
                request_dto = BulkValidateSeaFclFreightRatesRequest(rate_detail_id=self.request_dto.rate_detail_id,
                                                                    csv_url=self.request_dto.csv_url,
                                                                    rate_detail_session_id=rate_detail_session.id)

                BulkValidateSeaFclFreightRates.delay(request_dto.to_dict())

        return SaveRateDetailsResponse(success=True)

    async def _create_rate_detail_session(self, current_rate_detail_session) -> CreateRateDetailSessionResponse:
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": self.request_dto.rate_detail_id,
                "session_type": current_rate_detail_session.session_type,
                "data_format": "csv",
                "content": {"data": {"url": self.request_dto.csv_url}},
                "state": current_rate_detail_session.state,
                "stats": current_rate_detail_session.stats
            }
        )
        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()
