from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.services.locations.models.tenant_location import TenantLocation
from app.extensions.base_command import AsyncBaseCommand
from utility_app.services.locations.schemas.list_locations import ListLocationsRequestDto


class ListTenantLocations(AsyncBaseCommand):
    def __init__(self, request_dto: ListLocationsRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self):
        query = (
            select(TenantLocation)
            .where(TenantLocation.id.in_(list(self.request_dto.filters.id)))
            .options(
                selectinload(TenantLocation.region),
                selectinload(TenantLocation.sub_region),
                selectinload(TenantLocation.country),
            )
        )

        result = await self.db_session.execute(query)
        locations = result.scalars().all()

        return locations
