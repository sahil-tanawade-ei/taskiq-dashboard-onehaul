from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand

from app.services.rms.commands.create_rate_detail import CreateRateDetail
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.create_rate_one_assist_detail import CreateRateOneAssistDetail
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.repositories.rate_one_assist_detail_repository import RateOneAssistDetailRepository
from app.services.rms.schemas.create_rate_detail import CreateRateDetailRequest, CreateRateDetailResponse
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionResponse, \
    CreateRateDetailSessionRequest
from app.services.rms.schemas.create_rate_one_assist_detail import CreateRateOneAssistDetailRequest
from app.services.rms.schemas.get_current_rate_detail_session import GetCurrentRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.schemas.complete_sea_fcl_freight_rate_detail_schema import \
    CompleteSeaFclFreightRateDetailRequest, CompleteSeaFclFreightRateDetailResponse
from starlette.requests import Request

from app.utils.csv_manager import CSVManager


class CompleteSeaFclFreightRateDetail(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: CompleteSeaFclFreightRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.request = request
        self.rate_session_repo = RateDetailSessionRepository(db_session)
        self.detail_repo = RateDetailRepository(db_session=self.db_session)
        self.one_assist_repo = RateOneAssistDetailRepository(db_session=self.db_session)

    async def execute(self) -> CompleteSeaFclFreightRateDetailResponse:
        get_request_dto = GetCurrentRateDetailSessionRequest(rate_detail_id=self.request_dto.rate_detail_id)

        current_rate_detail_session = await GetCurrentRateDetailSession(
            db_session=self.db_session, request_dto=get_request_dto
        ).run()

        if current_rate_detail_session.session_type != RateDetailSessionSessionType.IMPORT.value:
            raise AppValidationError(details={"error": "invalid rate session"})

        rate_detail_session = await self._create_rate_detail_session()

        if self.request_dto.save_as_draft:
            await self._draft_rates(current_rate_detail_session)

        await self.db_session.commit()

        return CompleteSeaFclFreightRateDetailResponse.model_validate(rate_detail_session)

    async def _create_rate_detail_session(self
                                          ) -> CreateRateDetailSessionResponse:
        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": self.request_dto.rate_detail_id,
                "session_type": RateDetailSessionSessionType.COMPLETED,
                "data_format": "csv",
                "content": {"data": None},
                "state": RateDetailSessionState.ACTIVE
            }
        )

        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()

    async def _draft_rates(self, current_rate_detail_session):
        csv_url = current_rate_detail_session.content.data.get('url')
        csv_data = ReadFile(csv_url).read_csv()
        new_df = csv_data[csv_data['sea_fcl_freight_rate_id'].isnull() | (csv_data['sea_fcl_freight_rate_id'] == '')]

        if new_df.empty:
            return

        draft_rate_detail = await self.create_rate_details()

        await self.create_rate_one_assist_detail(draft_rate_detail)

        await self._create_draft_rate_detail_session(draft_rate_detail.id, new_df)

    async def create_rate_one_assist_detail(self, draft_rate_detail):
        one_assist = await self.one_assist_repo.find_by('rate_detail_id', self.request_dto.rate_detail_id)

        if one_assist:
            dto = CreateRateOneAssistDetailRequest(**one_assist.to_dict())
            dto.rate_detail_id = draft_rate_detail.id

            return await CreateRateOneAssistDetail(request=self.request, db_session=self.db_session,
                                                   request_dto=dto).run()

    async def create_rate_details(self) -> CreateRateDetailResponse:
        rate_detail = await self.detail_repo.find_by("id", self.request_dto.rate_detail_id)

        request_dto = CreateRateDetailRequest(**rate_detail.to_dict())
        response = await CreateRateDetail(request=self.request, db_session=self.db_session,
                                          request_dto=request_dto).run()
        return response

    async def _create_draft_rate_detail_session(self, rate_detail_id: int, new_df
                                                ) -> CreateRateDetailSessionResponse:

        csv_manager = CSVManager()

        df_csv_url = csv_manager.df_to_csv_url(
            new_df,
            filename=f"bulk-sea-fcl-freight-rates-validated-{rate_detail_id}.csv"
        )

        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": rate_detail_id,
                "session_type": RateDetailSessionSessionType.INITIAL,
                "data_format": "csv",
                "content": {"data": df_csv_url},
                "state": RateDetailSessionState.IN_PROGRESS
            }
        )

        return await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()
