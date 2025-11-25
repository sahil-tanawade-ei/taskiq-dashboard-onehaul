from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.rms_enums import RateConflictConflictType
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_service import (
    SeaFclFreightRateService,
)
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersion,
)
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import (
    SeaFclFreightRateRepository,
)


class GetSeaFclFreightRateConflictType(AsyncBaseCommand):
    def __init__(self, new_rate_id: int, conflicted_rate_id: int, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.new_rate_id = new_rate_id
        self.conflicted_rate_id = conflicted_rate_id
        self.sea_fcl_freight_repo = SeaFclFreightRateRepository(db_session=db_session)

    async def execute(self) -> RateConflictConflictType:
        query = select(SeaFclFreightRate).options(
            selectinload(SeaFclFreightRate.current_rate_version).selectinload(
                SeaFclFreightRateVersion.services
            ).selectinload(
                SeaFclFreightRateService.sea_fcl_freight_rate_charges
            )
        ).where(
            SeaFclFreightRate.id.in_([self.new_rate_id, self.conflicted_rate_id])
        )

        result = await self.sea_fcl_freight_repo.execute_query(query)

        new_rate = next(rate for rate in result if rate.id == self.new_rate_id)
        conflicted_rate = next(rate for rate in result if rate.id == self.conflicted_rate_id)

        new_version = new_rate.current_rate_version
        conflicted_version = conflicted_rate.current_rate_version

        version_fields = ["origin_free_days", "destination_free_days", "validity_basis", "origin_storage_free_days", "destination_storage_free_days"]

        version_same = all(
            getattr(new_version, field) == getattr(conflicted_version, field)
            for field in version_fields
        )

        def service_key(service: SeaFclFreightRateService):
            return (
                service.service_type,
                service.applicability,
                service.payment_term,
            )

        new_services_set = {service_key(s) for s in new_version.services}
        conflicted_services_set = {service_key(s) for s in conflicted_version.services}
        services_same = new_services_set == conflicted_services_set

        def charge_key(charge):
            return (
                charge.charge_code,
                charge.currency,
                charge.unit,
                charge.value,
                tuple(sorted(charge.included_charge_ids or [])),
                charge.is_included,
            )

        new_charges_set = {charge_key(c) for s in new_version.services for c in s.sea_fcl_freight_rate_charges}

        conflicted_charges_set = {
            charge_key(c) for s in conflicted_version.services for c in
            s.sea_fcl_freight_rate_charges
        }

        charges_same = new_charges_set == conflicted_charges_set

        if version_same and services_same and charges_same:
            return RateConflictConflictType.AS_VERSION
        else:
            return RateConflictConflictType.OVERLAPPING_VALIDITY
