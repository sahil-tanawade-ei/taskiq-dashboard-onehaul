import copy
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession

from utility_app.extensions.utils.read_file import ReadFile

import json
import ast
import uuid
from typing import Any
from app.constants.enums.rms_enums import (
    RateDetailSessionState
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand

from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository

from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.helper.validate_rms_csv_2 import ValidateRmsCsv2
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager
from app.core.redis_cache import redis_cache
from app.services.rms.schemas.rate_detail_session import RateCsvProcessingCount
from app.utils.json_helper import deep_parse_json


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
    def _deep_parse_json_safe(obj: Any, _seen: set | None = None) -> Any:
        """Recursively parse strings containing JSON or Python literals and protect against circular refs."""
        if _seen is None:
            _seen = set()
        obj_id = id(obj)
        if obj_id in _seen:
            return obj
        _seen.add(obj_id)

        # Strings: try json then ast.literal_eval
        if isinstance(obj, str):
            s = obj.strip()
            if not s:
                return obj
            # try JSON
            try:
                parsed = json.loads(s)
            except Exception:
                try:
                    parsed = ast.literal_eval(s)
                except Exception:
                    return obj
            return BulkValidateSeaFclFreightRates._deep_parse_json_safe(parsed, _seen)

        # dict
        if isinstance(obj, dict):
            return {k: BulkValidateSeaFclFreightRates._deep_parse_json_safe(v, _seen) for k, v in obj.items()}

        # list/tuple/set
        if isinstance(obj, (list, tuple, set)):
            container_type = type(obj)
            parsed_list = [BulkValidateSeaFclFreightRates._deep_parse_json_safe(v, _seen) for v in obj]
            return container_type(parsed_list)

        return obj

    @staticmethod
    def _prepare_row(row) -> dict:
        """Sanitize and deep-parse a pandas Series/row into native Python types.

        - Normalize empty-like tokens to None (case-insensitive)
        - Attempt to deep-parse nested JSON/Python-literal strings using project helper
          and always post-process with a safe parser to ensure nested stringified objects are converted.
        """
        # convert pandas Series -> dict if needed
        if hasattr(row, "to_dict"):
            row = row.to_dict()

        empty_tokens = {"", "null", "[]", "{}", "na", "n/a", "none", "nil", "nullptr"}

        for k, v in list(row.items()):
            # normalize string-like empties (case-insensitive)
            if isinstance(v, str) and v.strip().lower() in empty_tokens:
                row[k] = None
                continue
            # catch pandas NA / NaN (covers numpy.nan as well)
            if pd.isna(v):
                row[k] = None
                continue

        # First try the project's deep parser (may partially parse). Then always run a full recursive safe parser
        # to convert any remaining stringified literals into native objects and prevent circular-ref errors.
        try:
            parsed = deep_parse_json(row)
        except Exception:
            parsed = row

        # Always post-process with safe recursive parser to convert stringified dicts/lists remaining.
        parsed = BulkValidateSeaFclFreightRates._deep_parse_json_safe(parsed)

        return parsed

    @staticmethod
    def _prepare_batch(batch):
        # initialize columns in a pandas-friendly way
        batch["error"] = [{} for _ in range(len(batch))]
        batch["is_valid"] = [True for _ in range(len(batch))]
        batch['row_uniq_id'] = [str(uuid.uuid4()) for _ in range(len(batch))]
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
