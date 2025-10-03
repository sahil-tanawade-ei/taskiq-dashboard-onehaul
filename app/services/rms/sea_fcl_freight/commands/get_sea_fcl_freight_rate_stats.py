from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile
import pandas as pd

from app.core.error_handler import AppDatabaseError
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate_stats_schema import \
    GetSeaFclFreightRateStatsRequest, GetSeaFclFreightRateStatsResponse

from app.extensions.base_command import AsyncBaseCommand


class GetSeaFclFreightRateStats(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateStatsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateStatsResponse:
        rate_detail_id = int(self.request_dto.rate_detail_id)

        rate_detail_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=rate_detail_id)

        if not rate_detail_session or not rate_detail_session.content.data or not rate_detail_session.content.data.get(
                'df_csv_url'):
            raise AppDatabaseError(details={"error": "No active rate detail session found"})

        csv_url = rate_detail_session.content.data.get('df_csv_url')

        csv_data = ReadFile(file_path=csv_url).read_csv()

        rates_count = \
        csv_data[csv_data['sea_fcl_freight_rate_id'].apply(lambda x: pd.notnull(x) and str(x).isdigit())].shape[0]

        total_counts = len(csv_data)
        valid_rates = rates_count
        invalid_rates = total_counts - valid_rates

        response = GetSeaFclFreightRateStatsResponse(total_counts=total_counts, valid_rates=valid_rates,
                                                     invalid_rates=invalid_rates)

        return response
