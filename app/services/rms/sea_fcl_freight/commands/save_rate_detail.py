from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import RateDetailSessionState
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest, \
    CreateRateDetailSessionResponse
from app.services.rms.schemas.get_current_rate_detail_session import GetCurrentRateDetailSessionRequest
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

            await self._create_rate_detail_session(current_rate_detail_session
                                                   )

        return SaveRateDetailsResponse(success=True)

    async def _create_rate_detail_session(self, current_rate_detail_session) -> CreateRateDetailSessionResponse:
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": self.request_dto.rate_detail_id,
                "session_type": current_rate_detail_session.session_type,
                "data_format": "csv",
                "content": {"data": {"url": self.request_dto.csv_url}},
                "state": RateDetailSessionState.ACTIVE,
            }
        )
        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()
