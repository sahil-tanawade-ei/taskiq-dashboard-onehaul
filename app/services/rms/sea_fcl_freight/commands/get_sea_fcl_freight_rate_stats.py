import json

import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import RateDetailSessionState
from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate_stats_schema import (
    GetSeaFclFreightRateStatsRequest,
    GetSeaFclFreightRateStatsResponse,
)


class GetSeaFclFreightRateStats(AsyncBaseCommand):
    def __init__(self, request_dto: GetSeaFclFreightRateStatsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateStatsResponse:
        rate_detail_id = int(self.request_dto.rate_detail_id)

        rate_detail_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=rate_detail_id)

        if rate_detail_session.state == RateDetailSessionState.IN_PROGRESS.value:
            processing_counts = await redis_cache.get(f"{self.request_dto.rate_detail_id}-rates-validation-counts")

            if processing_counts:
                processing_counts = json.loads(processing_counts)

                return GetSeaFclFreightRateStatsResponse.model_validate(processing_counts)

        rate_exists = False
        csv_url = None

        if rate_detail_session and rate_detail_session.content.data and rate_detail_session.content.data.get(
                'df_csv_url'):
            csv_url = rate_detail_session.content.data.get('df_csv_url')
            rate_exists = True

        if not csv_url:
            csv_url = rate_detail_session.content.data.get('url')

        csv_data = ReadFile(file_path=csv_url).read_csv()

        rates_count = 0

        if rate_exists:
            rates_count = \
                csv_data[csv_data['sea_fcl_freight_rate_id'].apply(lambda x: pd.notnull(x) and str(x).isdigit())].shape[
                    0]
        total_rates = len(csv_data)

        added_rates_count = rates_count

        error_free_rates = csv_data['errors_count'].apply(lambda x: str(x).strip() == '0').sum()

        skipped_during_ingestion_rates_count = error_free_rates - added_rates_count

        remaining_rates = (total_rates - added_rates_count) + skipped_during_ingestion_rates_count

        response = GetSeaFclFreightRateStatsResponse(total_rates=total_rates,
                                                     error_free_rates=error_free_rates,
                                                     added_rates_count=added_rates_count,
                                                     skipped_during_ingestion_rates_count=skipped_during_ingestion_rates_count,
                                                     remaining_rates=remaining_rates)

        return response
