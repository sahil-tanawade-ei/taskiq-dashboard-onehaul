from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from app.constants.enums.rms_enums import RateConflictConflictType
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_conflict_repository import RateConflictRepository
from app.services.rms.sea_fcl_freight.commands.duplicate_sea_fcl_freight_rate import (
    DuplicateSeaFclFreightRate,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_version_repository import (
    SeaFclFreightRateVersionRepository,
)
from app.services.rms.sea_fcl_freight.schemas.duplicate_sea_fcl_freight_rate import (
    DuplicateSeaFclFreightRateRequest,
)
from app.services.rms.sea_fcl_freight.schemas.resolve_sea_fcl_freight_rate_conflict import (
    ResolveSeaFclFreightRateConflictRequest,
    ResolveSeaFclFreightRateConflictResponse,
)


class ResolveSeaFclFreightRateConflict(AsyncBaseCommand):
    def __init__(
            self, request: Request,
            request_dto: ResolveSeaFclFreightRateConflictRequest,
            db_session: AsyncSession
    ):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.request = request
        self.fcl_freight_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.rate_conflict_repo = RateConflictRepository(db_session=db_session)
        self.fcl_freight_version_repo = SeaFclFreightRateVersionRepository(db_session=db_session)

    async def execute(self) -> ResolveSeaFclFreightRateConflictResponse:
        rate_conflicts = await self.rate_conflict_repo.find_by_rate_detail_id(
            self.request_dto.rate_detail_id
        )

        for rate_conflict in rate_conflicts:
            if not rate_conflict:
                return ResolveSeaFclFreightRateConflictResponse.model_validate(
                    {"message": "no_conflict_found"}
                )

            if rate_conflict.resolved:
                return ResolveSeaFclFreightRateConflictResponse.model_validate(
                    {"message": "conflict_already_resolved"}
                )

            new_sea_fcl_freight_rate_id = rate_conflict.resource_id
            conflicted_sea_fcl_freight_rate_id = rate_conflict.conflicted_resource_id

            query = (
                select(SeaFclFreightRate)
                .options(selectinload(SeaFclFreightRate.current_rate_version))
                .where(
                    SeaFclFreightRate.id.in_(
                        [new_sea_fcl_freight_rate_id, conflicted_sea_fcl_freight_rate_id]
                    )
                )
            )

            rates = await self.fcl_freight_repo.execute_query(query)

            sea_fcl_freight_rate = next(
                (r for r in rates if r.id == new_sea_fcl_freight_rate_id), None
            )
            conflicted_rate = next(
                (r for r in rates if r.id == conflicted_sea_fcl_freight_rate_id), None
            )

            accepted_rate_id = rate_conflict.accepted_resource_id

            if rate_conflict.conflict_type == RateConflictConflictType.AS_VERSION.value:
                await self._resolve_as_version_conflict(sea_fcl_freight_rate, conflicted_rate, accepted_rate_id)
            elif rate_conflict.conflict_type == RateConflictConflictType.OVERLAPPING_VALIDITY.value:
                await self._resolve_validity_overlap_conflict(sea_fcl_freight_rate, conflicted_rate, accepted_rate_id)
            else:
                raise AppValidationError(
                    details={"conflict_type": f"Unsupported conflict type {rate_conflict.conflict_type}"}
                )

            await self.rate_conflict_repo.mark_as_resolved(rate_conflict.id)

        return ResolveSeaFclFreightRateConflictResponse.model_validate(
            {"message": "conflict_resolved"}
        )

    async def _resolve_as_version_conflict(self, rate, conflicted_rate, accepted_id: int):
        if accepted_id == conflicted_rate.id:
            await self._deactivate_rate(rate)
            await self._activate_rate(conflicted_rate)
        elif accepted_id == rate.id:
            await self._deactivate_rate(conflicted_rate)
            await self.fcl_freight_repo.upgrade_current_version(rate.id)

    async def _resolve_validity_overlap_conflict(self, rate, conflicted_rate, accepted_id: int):
        rate_version = rate.current_rate_version
        conflicted_rate_version = conflicted_rate.current_rate_version

        r_start, r_end = rate_version.validity_start_date.date(), rate_version.validity_end_date.date()
        c_start, c_end = conflicted_rate_version.validity_start_date.date(), conflicted_rate_version.validity_end_date.date()

        if r_start <= c_end and c_start <= r_end:
            if accepted_id == rate.id:
                if c_start < r_end < c_end:
                    validity_start_date = datetime.combine(
                        r_end + timedelta(days=1), datetime.min.time()
                    )
                    await self._update_validity(conflicted_rate, validity_start_date,
                                                conflicted_rate_version.validity_end_date)
                    await self._activate_rate(conflicted_rate)
                elif c_start < r_start < c_end:
                    validity_end_date = datetime.combine(r_start - timedelta(days=1), datetime.max.time())
                    await self._update_validity(conflicted_rate, conflicted_rate_version.validity_start_date,
                                                validity_end_date)
                    await self._activate_rate(conflicted_rate)
                else:
                    await self._deactivate_rate(conflicted_rate)

            elif accepted_id == conflicted_rate.id:
                if r_start < c_end < r_end:
                    validity_start_date = datetime.combine(c_end + timedelta(days=1), datetime.min.time())
                    await self._update_validity(rate, validity_start_date, rate_version.validity_end_date)
                    await self._activate_rate(rate)
                elif r_start < c_start < r_end:
                    validity_end_date = datetime.combine(c_start - timedelta(days=1), datetime.max.time())
                    await self._update_validity(rate, rate_version.validity_start_date, validity_end_date)
                    await self._activate_rate(rate)
                elif c_start <= r_start and r_end <= c_end:
                    await self._deactivate_rate(rate)
                else:
                    left_end = datetime.combine(c_start - timedelta(days=1), datetime.max.time())
                    right_start = datetime.combine(c_end + timedelta(days=1), datetime.min.time())
                    if r_start <= left_end.date():
                        await self._update_validity(rate, rate_version.validity_start_date, left_end)
                    if right_start.date() <= r_end:
                        await self._split_rate(rate, right_start, rate_version.validity_end_date)

    async def _deactivate_rate(self, rate):
        await self.fcl_freight_repo.mark_as_inactive(rate)

    async def _activate_rate(self, rate):
        await self.fcl_freight_repo.mark_as_active(rate)

    async def _update_validity(self, rate, start: datetime, end: datetime):
        await self.fcl_freight_version_repo.update_validities(
            rate.current_rate_version.id, start, end
        )

    async def _split_rate(self, rate, start: datetime, end: datetime):
        dto = DuplicateSeaFclFreightRateRequest.model_validate(
            {
                "sea_fcl_freight_rate_id": rate.id,
                "validity_start_date": start,
                "validity_end_date": end,
            }
        )

        await DuplicateSeaFclFreightRate(db_session=self.db_session, request_dto=dto, request=self.request).run()
