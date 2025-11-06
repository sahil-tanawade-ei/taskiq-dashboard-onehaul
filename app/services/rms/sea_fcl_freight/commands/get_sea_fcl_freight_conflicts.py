from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rate_conflict import RateConflict
from app.services.rms.repositories.rate_conflict_repository import RateConflictRepository
from app.services.rms.sea_fcl_freight.commands.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.get_sea_fcl_freight_rate_conflicts import (
    GetSeaFclFreightRateConflictDto,
    GetSeaFclFreightRateConflictRequest,
    GetSeaFclFreightRateConflictResponse,
)
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_freight_rates import (
    ListSeaFclFreightRateRequest,
)


class GetSeaFclFreightConflicts(AsyncBaseCommand):
    def __init__(self, request: Request, db_session: AsyncSession, request_dto: GetSeaFclFreightRateConflictRequest):
        super().__init__(db_session)
        self.request = request
        self.request_dto = request_dto
        self.rate_conflict_repo = RateConflictRepository(db_session=db_session)

    async def execute(self) -> GetSeaFclFreightRateConflictResponse:
        rate_detail = await self.rate_conflict_repo.find_by_id(self.request_dto.rate_detail_id)

        if not rate_detail:
            raise AppValidationError(details={"rate_detail_id": "Rate detail not found"})

        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit

        query = select(RateConflict).where(RateConflict.rate_detail_id == self.request_dto.rate_detail_id)

        total_count = await self.rate_conflict_repo.find_total_count_by_query(query)

        paginated_query = query.offset((page - 1) * page_limit).limit(page_limit)

        rate_conflicts = await self.rate_conflict_repo.execute_query(paginated_query)

        if not rate_conflicts:
            return GetSeaFclFreightRateConflictResponse.model_validate({"data": [], "total_count": total_count})

        sea_fcl_freight_rate_ids = (
                {conflict.resource_id for conflict in rate_conflicts}
                | {conflict.conflicted_resource_id for conflict in rate_conflicts}
        )

        list_fcl_freight_rate_dto = await ListSeaFclFreightRateRequest.model_validate(
            {
                "filters": {"id": list(sea_fcl_freight_rate_ids)},
                "page": 1,
                "page_limit": page_limit * 2,
            }
        )

        sea_fcl_freight_rates = await ListSeaFclFreightRates(
            request_dto=list_fcl_freight_rate_dto,
            db_session=self.db_session,
            request=self.request
        ).run()

        rate_lookup = {rate.id: rate for rate in sea_fcl_freight_rates.data}

        conflicts_dto = []

        for conflict in rate_conflicts:
            existing_rate = rate_lookup.get(conflict.resource_id)
            conflicted_rate = rate_lookup.get(conflict.conflicted_resource_id)

            if existing_rate and conflicted_rate:
                conflicts_dto.append(
                    GetSeaFclFreightRateConflictDto.model_validate(
                        {
                            "id": conflict.id,
                            "conflict_type": conflict.conflict_type,
                            "existing_rate": existing_rate,
                            "conflicted_rate": conflicted_rate,
                        }
                    )
                )

        return GetSeaFclFreightRateConflictResponse.model_validate(
            {"data": conflicts_dto, "total_count": total_count, "page": page, "page_limit": page_limit}
        )
