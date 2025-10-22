
import copy
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from utility_app.extensions.utils.read_file import ReadFile

import json
from app.constants.enums.rms_enums import (
    RateDetailSessionState
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand

from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository

from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.helper.validate_rms_csv_2 import ValidateRmsCsv2
from app.services.rms.sea_fcl_freight.helper.validate_rms_csv_data import ValidateRmsCsvData
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.core.redis_cache import redis_cache
from app.services.rms.schemas.rate_detail_session import RateCsvProcessingCount
from app.utils.json_helper import deep_parse_json, get_int_value


class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.mandatory_service_charge_codes = None
        self.redis_cache = redis_cache


    async def execute(self) -> BulkValidateSeaFclFreightRatesResponse:
        rate_detail = await self._get_rate_detail()

        csv_manager = CSVManager()

        read_file = ReadFile(self.request_dto.csv_url)
        data = read_file.read_csv()
        total_rates_count = len(data)
        new_df = pd.DataFrame()

        file_data = read_file.read_csv_in_batches(chunksize=5)
        processed_count = 0
        errors_count = 0
        rms_csv_validator = ValidateRmsCsv2(db_session=self.db_session)

        for chunk in file_data:
            batch = self._prepare_batch(chunk)

            for idx, row in batch.iterrows():
                print(f"proceesed_rows:: {processed_count}")

                row = self._prepare_row(row)
                row_copy = copy.deepcopy(row)

                row_copy = await rms_csv_validator._validate_row(row_copy)
                new_df = pd.concat([new_df, pd.DataFrame([row_copy])], ignore_index=True)

                processed_count += 1
                if row_copy['is_valid'] is False:
                    errors_count += 1

            #await self.set_redis_counts(total_rates_count, processed_count, errors_count)

        csv_url = csv_manager.df_to_csv_url(
            new_df,
            f"bulk-sea-fcl-freight-rates-validated-{rate_detail.id}.csv"
        )

        if self.request_dto.rate_detail_session_id:
            await self._update_rate_detail_session(self.request_dto.rate_detail_session_id, csv_url)

        await self.db_session.commit()

        #await self.flush_redis_counts()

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
    def _prepare_row(row) -> dict:
        row = row.to_dict()
        for k, v in row.items():
            if v in ["", "null", "[]", "{}"]:
                row[k] = None

        return deep_parse_json(row)

    @staticmethod
    def _prepare_batch(batch):
        batch["error"] = pd.Series([{}] * len(batch), index=batch.index)
        batch["is_valid"] = pd.Series([True] * len(batch), index=batch.index)
        batch['row_uniq_id'] = batch.apply(lambda _: str(BulkValidateSeaFclFreightRates._generate_random_uuid()),
                                           axis=1)
        return batch

    async def _update_rate_detail_session(self, rate_detail_session_id: int, csv_url: str) -> None:
        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": rate_detail_session_id,
                "state": RateDetailSessionState.ACTIVE,
                "content": {"data": {"url": csv_url}},
            }
        )

        await UpdateRateDetailSession(db_session=self.db_session, request_dto=update_dto).run()

    @staticmethod
    def _generate_random_uuid() -> str:
        import uuid
        return str(uuid.uuid4())

    async def set_redis_counts(self, total_rates_count, processed_count, errors_count):
        value = RateCsvProcessingCount(total_rates=total_rates_count, errors_count=errors_count,
                                       processed_rates=processed_count)
        value = json.dumps(value.to_dict())
        await self.redis_cache.set(f"{self.request_dto.rate_detail_id}-rates-validation-counts", value)

    async def flush_redis_counts(self):
        redis_cache.delete(f"{self.request_dto.rate_detail_id}-rates-validation-counts")
