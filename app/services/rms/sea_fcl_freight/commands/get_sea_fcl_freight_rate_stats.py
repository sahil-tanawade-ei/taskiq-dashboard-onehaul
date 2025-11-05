import json

import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import RateDetailSessionState
from app.core.error_handler import AppValidationError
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

        if not rate_detail_session:
            raise AppValidationError(
                details={"rate_detail_id": ["No rate detail session found for the given rate detail id."]})

        if rate_detail_session.state == RateDetailSessionState.IN_PROGRESS.value:
            processing_counts = await redis_cache.get(f"{self.request_dto.rate_detail_id}-rates-validation-counts")

            if processing_counts:
                processing_counts = json.loads(processing_counts)

                return GetSeaFclFreightRateStatsResponse.model_validate(processing_counts)

        stats = rate_detail_session.stats

        if not stats:
            raise AppValidationError(
                details={"rate_detail_id": ["No rate detail session found for the given rate detail id."]})

        total_rates = stats.get('total_records', 0)

        added_rates_count = stats.get('added_rates_count', 0)

        errors_count = stats.get('errors_count', 0)

        error_free_rates = total_rates - errors_count

        skipped_during_ingestion_rates_count = error_free_rates - added_rates_count

        remaining_rates = errors_count + skipped_during_ingestion_rates_count

        response = GetSeaFclFreightRateStatsResponse(total_rates=total_rates,
                                                     error_free_rates=error_free_rates,
                                                     added_rates_count=added_rates_count,
                                                     skipped_during_ingestion_rates_count=skipped_during_ingestion_rates_count,
                                                     remaining_rates=remaining_rates)

        return response
