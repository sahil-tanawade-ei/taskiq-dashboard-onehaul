from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import (
    RateDetailSessionState,
    RateProcessingRedisKeys,
    SeaFclFreightRateState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.helper.rms_redis_helper import RmsRedisHelper
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.rate_detail_session import (
    RateCsvProcessingCount,
    RateDetailSessionStats,
)
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.schemas.import_sea_fcl_freight_rates_schema import (
    ImportSeaFclFreightRatesRequest,
    ImportSeaFclFreightRatesResponse,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import (
    SeaFclFreightRateUpdateState,
)


class ImportSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request_dto: ImportSeaFclFreightRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)
        self.rate_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)
        self.rms_redis_helper = RmsRedisHelper(rate_detail_id=self.request_dto.rate_detail_id,
                                               key=RateProcessingRedisKeys.RATES_PROCESSING_COUNT.value)

    async def execute(self) -> ImportSeaFclFreightRatesResponse:
        rate_detail_id = int(self.request_dto.rate_detail_id)

        import_rates_response = await self._import_rates(rate_detail_id=rate_detail_id)

        rate_detail = await self.rate_detail_repo.find_by_id(rate_detail_id)

        await self.rate_detail_repo.mark_as_active(rate_detail=rate_detail)

        if self.request_dto.rate_detail_session_id:
            await self._update_rate_detail_session(self.request_dto.rate_detail_session_id, import_rates_response)

        await self.db_session.commit()

        await self.rms_redis_helper.flush_redis_counts()

        return ImportSeaFclFreightRatesResponse()

    async def _import_rates(self, rate_detail_id: int) -> dict:
        query = (
            select(SeaFclFreightRate)
            .where(
                SeaFclFreightRate.rate_detail_id == rate_detail_id,
                SeaFclFreightRate.state.in_([
                    SeaFclFreightRateState.DRAFT.value,
                    SeaFclFreightRateState.REVIEWED.value
                ])
            )
        )

        rate = await self.db_session.execute(query)
        rates = rate.scalars().all()
        added_rates_count = 0

        stats = self.request_dto.stats or {}

        total_records = stats.get('total_records', 0)

        for rate in rates:
            dto = SeaFclFreightRateUpdateState(state=SeaFclFreightRateState.ACTIVE, id=rate.id)

            await self.rate_repo.update_sea_fcl_freight_rate_state(update_dto=dto)

            added_rates_count += 1

            await self.set_redis_counts(total_records, added_rates_count)

        return {'added_rates_count': len(rates)}

    async def _update_rate_detail_session(self, rate_detail_session_id: int, import_rates_response: dict) -> None:
        stats = self.request_dto.stats or {}

        total_records = stats.get('total_records', 0)

        valid_records = stats.get('valid_records', 0)

        errors_count = total_records - import_rates_response.get('added_rates_count', 0)

        stats = RateDetailSessionStats(total_records=total_records,
                                       added_rates_count=import_rates_response.get('added_rates_count'),
                                       errors_count=errors_count, valid_records=valid_records)

        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": rate_detail_session_id,
                "state": RateDetailSessionState.ACTIVE,
                "stats": stats.to_dict()

            }
        )

        await UpdateRateDetailSession(db_session=self.db_session, request_dto=update_dto).run()

    async def set_redis_counts(self, total_records, added_rates_count):
        dto = RateCsvProcessingCount(total_records=total_records,
                                     processed_records=added_rates_count)

        await self.rms_redis_helper.set_redis_counts(dto)
