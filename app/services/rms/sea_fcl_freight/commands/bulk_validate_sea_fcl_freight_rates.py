import copy
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from utility_app.extensions.utils.read_file import ReadFile

import json

import uuid
from app.constants.enums.rms_enums import (
    RateDetailSessionState, RateProcessingRedisKeys
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand

from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.rate_detail_session import RateCsvProcessingCount, RateDetailSessionStats

from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.repositories.helper.rms_redis_helper import RmsRedisHelper
from app.services.rms.sea_fcl_freight.helper.json_cleaner import JsonCleaner
from app.services.rms.sea_fcl_freight.helper.validate_rms_csv_2 import ValidateRmsCsv2
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.core.redis_cache import redis_cache


class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.mandatory_service_charge_codes = None
        self.redis_cache = redis_cache
        self.rms_redis_helper = RmsRedisHelper(rate_detail_id=self.request_dto.rate_detail_id,
                                               key=RateProcessingRedisKeys.RATES_PROCESSING_COUNT.value)

    async def execute(self) -> BulkValidateSeaFclFreightRatesResponse:
        rate_detail = await self._get_rate_detail()

        csv_manager = CSVManager()

        read_file = ReadFile(self.request_dto.csv_url)
        data = read_file.read_csv()
        total_records = len(data)
        new_df = pd.DataFrame()

        file_data = read_file.read_csv_in_batches(chunksize=5)
        processed_records = 0
        errors_count = 0
        valid_records = 0
        rms_csv_validator = ValidateRmsCsv2(db_session=self.db_session)

        total_errors_count = 0
        total_auto_detections_count = 0
        for chunk in file_data:
            batch = self._prepare_batch(chunk)

            for idx, row in batch.iterrows():
                row = JsonCleaner._prepare_row(row)
                row_copy = copy.deepcopy(row)
                row_copy = await rms_csv_validator._validate_row(row_copy)

                keys = row_copy.keys()
                new_row = {}
                for key in keys:
                    new_row[key] = json.dumps(row_copy[key])

                new_df = pd.concat([new_df, pd.DataFrame([new_row])], ignore_index=True)

                processed_records += 1

                if int(row_copy.get('errors_count')) > 0:
                    total_errors_count += int(row_copy.get('errors_count'))
                    errors_count += 1
                else:
                    valid_records += 1

                total_auto_detections_count += int(row_copy.get('auto_detections_count', 0))

            await self.set_redis_counts(total_records, processed_records, errors_count, valid_records,
                                        total_errors_count, total_auto_detections_count)

        csv_url = csv_manager.df_to_csv_url(
            new_df,
            f"bulk-sea-fcl-freight-rates-validated-{rate_detail.id}.csv"
        )

        valid_records = total_records - errors_count

        stats = RateDetailSessionStats(total_records=total_records, errors_count=errors_count,
                                       valid_records=valid_records)

        if self.request_dto.rate_detail_session_id:
            await self._update_rate_detail_session(self.request_dto.rate_detail_session_id, csv_url, stats)

        await self.db_session.commit()

        # await self.rms_redis_helper.flush_redis_counts()

        return BulkValidateSeaFclFreightRatesResponse.model_validate({
            "rate_detail_id": rate_detail.id,
            "csv_url": csv_url,
        })

    async def _get_rate_detail(self):
        rate_detail = await self.rate_detail_repo.find_by("id", self.request_dto.rate_detail_id)
        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found."})
        return rate_detail

    @staticmethod
    def _prepare_batch(batch):
        batch['row_uniq_id'] = [str(uuid.uuid4()) for _ in range(len(batch))]
        return batch

    async def _update_rate_detail_session(self, rate_detail_session_id: int, csv_url: str,
                                          stats: RateDetailSessionStats) -> None:

        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": rate_detail_session_id,
                "state": RateDetailSessionState.ACTIVE,
                "content": {"data": {"url": csv_url}},
                "stats": stats.to_dict(),
            }
        )

        await UpdateRateDetailSession(db_session=self.db_session, request_dto=update_dto).run()

    @staticmethod
    def _generate_random_uuid() -> str:
        import uuid
        return str(uuid.uuid4())

    async def set_redis_counts(self, total_records, processed_records, errors_count, valid_records, total_errors_count,
                               total_auto_detections_count):
        dto = RateCsvProcessingCount(total_records=total_records,
                                     processed_records=processed_records,
                                     errors_count=errors_count, valid_records=valid_records,
                                     total_errors_count=total_errors_count,
                                     total_auto_detections_count=total_auto_detections_count)

        await self.rms_redis_helper.set_redis_counts(dto)
