from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateDetailSessionState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.create_rate_detail_session import CreateRateDetailSession
from app.services.rms.commands.get_current_rate_detail_session import GetCurrentRateDetailSession
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.create_rate_detail_session import CreateRateDetailSessionRequest
from app.services.rms.schemas.get_current_rate_detail_session import (
    GetCurrentRateDetailSessionRequest,
)
from app.services.rms.schemas.rate_detail_session import RateDetailSessionStats
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.back_sea_fcl_freight_rates_schema import (
    BackSeaFclFreightRatesRequest,
    BackSeaFclFreightRatesResponse,
)

BACK_SEA_FCL_FREIGHT_RATES_STAGES = {
    RateDetailSessionSessionType.IMPORT.value: RateDetailSessionSessionType.REVIEW.value,
    RateDetailSessionSessionType.REVIEW.value: RateDetailSessionSessionType.VALIDATION.value,
    RateDetailSessionSessionType.VALIDATION.value: RateDetailSessionSessionType.INITIAL.value,
    RateDetailSessionSessionType.INITIAL.value: RateDetailSessionSessionType.INITIAL.value}


class BackSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request_dto: BackSeaFclFreightRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.fcl_rates_repo = SeaFclFreightRateRepository(db_session=self.db_session)
        self.rate_session_repo = RateDetailSessionRepository(db_session=self.db_session)

    async def execute(self) -> BackSeaFclFreightRatesResponse:
        get_request_dto = GetCurrentRateDetailSessionRequest(rate_detail_id=self.request_dto.rate_detail_id)

        current_rate_detail_session = await GetCurrentRateDetailSession(
            db_session=self.db_session, request_dto=get_request_dto
        ).run()

        current_session_type = current_rate_detail_session.session_type

        if current_session_type == RateDetailSessionSessionType.INITIAL.value and not self.request_dto.reset_csv_data:
            raise AppValidationError(
                details={"error": "Cannot go back from the initial state."}
            )

        if current_session_type == RateDetailSessionSessionType.REVIEW.value:
            await self.inactive_rates()

        previous_session_type = BACK_SEA_FCL_FREIGHT_RATES_STAGES[current_session_type]

        is_validated = False

        if self.request_dto.reset_csv_data and previous_session_type == RateDetailSessionSessionType.INITIAL.value:
            is_validated = True

        previous_session_data = await self.rate_session_repo.get_session_with_type(
            rate_detail_id=self.request_dto.rate_detail_id,
            session_type=RateDetailSessionSessionType(previous_session_type), is_validated=is_validated)

        if not previous_session_data:
            raise AppValidationError(
                details={"error": "Something went wrong. Previous session data not found."}
            )

        if current_session_type == RateDetailSessionSessionType.VALIDATION.value and self.request_dto.csv_url:
            csv_url = self.request_dto.csv_url
        else:
            csv_url = previous_session_data.content.data.get("url")

        await self._create_rate_detail_session(csv_url, previous_session_data, current_rate_detail_session)

        await self.db_session.commit()

        return BackSeaFclFreightRatesResponse(success=True)

    async def _create_rate_detail_session(self, csv_url: str, previous_session_data,
                                          current_rate_detail_session) -> None:
        stats = RateDetailSessionStats()

        if previous_session_data.session_type == RateDetailSessionSessionType.INITIAL.value:
            stats_data = current_rate_detail_session.stats
            stats.total_records = stats_data.get('total_records', 0)

        create_dto = CreateRateDetailSessionRequest.model_validate(
            {
                "rate_detail_id": self.request_dto.rate_detail_id,
                "session_type": previous_session_data.session_type,
                "data_format": "csv",
                "content": {"data": {"url": csv_url}},
                "state": RateDetailSessionState.ACTIVE,
                "stats": stats.to_dict(),
                "is_validated": False
            }
        )

        await CreateRateDetailSession(db_session=self.db_session, request_dto=create_dto).run()

    async def inactive_rates(self) -> None:
        await self.fcl_rates_repo.mark_rate_details_rates_inactive(self.request_dto.rate_detail_id)
