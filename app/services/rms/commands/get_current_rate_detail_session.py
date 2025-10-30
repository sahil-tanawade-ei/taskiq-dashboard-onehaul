from http.client import responses

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import MaxPageLimit
from app.constants.enums.rms_enums import RateDetailSessionState, RateProcessingRedisKeys
from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.list_tenant_charge_codes import ListTenantChargeCodes
from app.services.charge_codes.schemas.list_tenant_charge_codes import ListTenantChargeCodesRequestDto, \
    AllowedFilterFields
from app.services.rms.repositories.helper.rms_redis_helper import RmsRedisHelper
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.get_current_rate_detail_session import (
    GetCurrentRateDetailSessionRequest,
    GetCurrentRateDetailSessionResponse,
)
from app.services.rms.schemas.rate_detail_session import RateCsvProcessingCount

from utility_app.extensions.utils.read_file import ReadFile
import json
from collections import defaultdict


class GetCurrentRateDetailSession(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetCurrentRateDetailSessionRequest):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> GetCurrentRateDetailSessionResponse:
        rate_detail_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=self.request_dto.rate_detail_id
        )

        response = GetCurrentRateDetailSessionResponse.model_validate(rate_detail_session)

        if rate_detail_session.state == RateDetailSessionState.IN_PROGRESS.value:
            await self.set_live_rates_stats(response)

        if self.request_dto.charge_codes_required:
            charge_codes = await self.fetch_charge_codes(rate_detail_session)
            response.charge_codes = charge_codes
        return response

    async def fetch_charge_codes(self, rate_detail_session):
        csv_url = None

        if rate_detail_session and rate_detail_session.content.data and rate_detail_session.content.data.get(
                'url'):
            csv_url = rate_detail_session.content.data.get('url')

        if csv_url:
            df = ReadFile(csv_url).read_csv()
            service_lineitems_map = defaultdict(set)

            for s in df['services']:
                if not s:
                    continue
                try:
                    data = json.loads(s) if isinstance(s, str) else s

                    for service_name, service_data in data.items():
                        line_items = service_data.get("line_items", {})
                        for key in line_items.keys():
                            numeric_id = int(key.split('_')[-1])
                            service_lineitems_map[service_name].add(numeric_id)
                except Exception as e:
                    pass

            service_lineitems_map = {k: sorted(v) for k, v in service_lineitems_map.items()}

            responses = {}

            for key, value in service_lineitems_map.items():
                filters = AllowedFilterFields(id=value)
                request_dto = ListTenantChargeCodesRequestDto(filters=filters, page_limit=MaxPageLimit.MAX.value)
                result = await ListTenantChargeCodes(request_dto=request_dto, db_session=self.db_session).run()
                responses[key] = result.data
            return responses

    async def set_live_rates_stats(self, response: GetCurrentRateDetailSessionResponse):
        rms_redis_helper = RmsRedisHelper(rate_detail_id=self.request_dto.rate_detail_id,
                                          key=RateProcessingRedisKeys.RATES_PROCESSING_COUNT.value)

        key = rms_redis_helper.get_rates_processing_count_key()

        processing_counts = await redis_cache.get(key)

        if processing_counts:
            processing_counts = json.loads(processing_counts) or {}

            total_records = processing_counts.get('total_records')
            processed_records = processing_counts.get('processed_records')
            errors_count = processing_counts.get('errors_count')
            added_rates_count = processing_counts.get('added_rates_count')
            valid_records = processing_counts.get('valid_records')
            total_errors_count = processing_counts.get('total_errors_count')
            total_auto_detections_count = processing_counts.get('total_auto_detections_count')

            live_stats = RateCsvProcessingCount(total_records=total_records, processed_records=processed_records,
                                                errors_count=errors_count, added_rates_count=added_rates_count,
                                                valid_records=valid_records, total_errors_count=total_errors_count,
                                                total_auto_detections_count=total_auto_detections_count)
            response.live_rates_stats = live_stats
