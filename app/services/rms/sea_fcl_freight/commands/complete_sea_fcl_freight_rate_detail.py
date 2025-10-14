from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionState
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionResponse, \
    CreateRateDetailSessionRequest
from app.services.rms.schemas.get_current_rate_detail_session import GetCurrentRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.complete_sea_fcl_freight_rate_detail_schema import \
    CompleteSeaFclFreightRateDetailRequest, CompleteSeaFclFreightRateDetailResponse


class CompleteSeaFclFreightRateDetail(AsyncBaseCommand):
    def __init__(self, request_dto: CompleteSeaFclFreightRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.detail_repo = RateDetailRepository(db_session=self.db_session)

    async def execute(self) -> CompleteSeaFclFreightRateDetailResponse:
        rate_detail_session = await self._create_rate_detail_session()

        return CompleteSeaFclFreightRateDetailResponse.model_validate(rate_detail_session)

    async def _create_rate_detail_session(self
                                          ) -> CreateRateDetailSessionResponse:

        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": self.request_dto.rate_detail_id,
                "session_type": RateDetailSessionSessionType.COMPLETED,
                "data_format": "csv",
                "content": {"data": None},
                "state": RateDetailSessionState.ACTIVE,
            }
        )
        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()
