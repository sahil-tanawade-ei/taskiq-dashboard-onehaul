import copy
import json
import uuid

import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
from utility_app.constants.enums.global_enums import ServiceType
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import RateDetailSessionState, RateProcessingRedisKeys
from app.core.error_handler import AppValidationError
from app.core.redis_cache import redis_cache
from app.core.request_context import get_context_headers
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.helper.rms_redis_helper import RmsRedisHelper
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.rate_detail_session import (
    RateCsvProcessingCount,
    RateDetailSessionStats,
)
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.helper.json_cleaner import JsonCleaner
from app.services.rms.sea_fcl_freight.helper.validate_rms_csv_2 import ValidateRmsCsv2
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
    BulkValidateSeaFclFreightRatesResponse,
)
from app.utils.csv_manager import CSVManager


class BulkValidateSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: BulkValidateSeaFclFreightRatesRequest):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

        self.redis_cache = redis_cache
        self.rms_redis_helper = RmsRedisHelper(rate_detail_id=self.request_dto.rate_detail_id,
                                               key=RateProcessingRedisKeys.RATES_PROCESSING_COUNT.value)

    async def execute(self) -> BulkValidateSeaFclFreightRatesResponse:
        rate_detail = await self._get_rate_detail()

        mandatory_service_charge_codes = await self.set_mandatory_service_charge_codes()

        csv_manager = CSVManager()

        read_file = ReadFile(self.request_dto.csv_url)

        new_df = pd.DataFrame()

        file_data = read_file.read_csv()
        total_records = len(file_data)

        processed_records = 0
        errors_count = 0
        valid_records = 0
        rms_csv_validator = ValidateRmsCsv2(db_session=self.db_session,
                                            mandatory_service_charge_codes=mandatory_service_charge_codes)

        total_errors_count = 0
        total_auto_detections_count = 0

        file_data = self._prepare_data(file_data)

        for index in range(total_records):
            row = file_data.iloc[index].to_dict()

            prepared_row = JsonCleaner._prepare_row(row)

            row_copy = copy.deepcopy(prepared_row)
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

        await self.rms_redis_helper.flush_redis_counts()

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
    def _prepare_data(batch):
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

    async def set_mandatory_service_charge_codes(self):
        charge_code_repo = TenantChargeCodeRepository(db_session=self.db_session)

        context_headers = get_context_headers()

        tenant_entity_ids = int(context_headers.get("tenant_entity_id"))

        response = await charge_code_repo.fetch_mandatory_service_charge_codes(
            tenant_entity_ids_list=[tenant_entity_ids])

        service_charge_code_mappings = {}

        for charge_code_data in response:
            service = charge_code_data.get('service_type')
            applicability = charge_code_data.get('applicability')

            if applicability == ChargeCodeApplicability.BOTH.value:
                applicabilities = [ChargeCodeApplicability.DESTINATION.value, ChargeCodeApplicability.ORIGIN.value]
            else:
                applicabilities = [applicability]

            if service == ServiceType.DOCUMENTS_AND_ADMIN.value:
                for applicability in applicabilities:
                    service = f"{applicability}-{ServiceType.DOCUMENTS_AND_ADMIN.value}"

            if service == ServiceType.PORT_AND_TERMINAL.value:
                for applicability in applicabilities:
                    service = f"{applicability}-{ServiceType.PORT_AND_TERMINAL.value}"

            if service == ServiceType.HAULAGE_FREIGHT.value:
                for applicability in applicabilities:
                    service = f"{applicability}-{ServiceType.HAULAGE_FREIGHT.value}"

            code = charge_code_data.get('code')
            code_id = charge_code_data.get('id')
            key = f"{code}_{code_id}"

            if service not in service_charge_code_mappings:
                codes_data = {"mandatory_codes": key, "default_unit": charge_code_data.get('default_unit')}
                service_charge_code_mappings[service] = [codes_data]
            else:
                service_data = service_charge_code_mappings[service]
                codes_data = {"mandatory_codes": key, "default_unit": charge_code_data.get('default_unit')}
                service_data.append(codes_data)
                service_charge_code_mappings[service] = service_data
        return service_charge_code_mappings
