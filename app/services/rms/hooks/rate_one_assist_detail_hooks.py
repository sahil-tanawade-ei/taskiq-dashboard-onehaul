from sqlalchemy.ext.asyncio import AsyncSession

from app.core.base_hooks import BaseHooks
from app.core.error_handler import AppValidationError
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.rms.models.rate_one_assist_detail import RateOneAssistDetail


class RateOneAssistDetailHook(BaseHooks):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=RateOneAssistDetail)
        self.tenant_location_repo = TenantLocationRepository(db_session=db_session)

    async def validate_country_ids(self, instance: RateOneAssistDetail):
        country_ids = [instance.origin_country_id, instance.destination_country_id]
        tenant_locations = await self.tenant_location_repo.where_in('id', country_ids)
        valid_country_ids = {loc.id for loc in tenant_locations}

        if instance.origin_country_id not in valid_country_ids:
            raise AppValidationError(
                details={"origin_country_id": f"Country ID {instance.origin_country_id} is not valid"}
            )

        if instance.destination_country_id not in valid_country_ids:
            raise AppValidationError(
                details={"destination_country_id": f"Country ID {instance.destination_country_id} is not valid"}
            )
