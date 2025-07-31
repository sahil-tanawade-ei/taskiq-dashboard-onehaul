from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.locations.commands.get_locations_for_tenant import GetLocationsForTenant
from utility_app.services.locations.schemas.get_locations_for_tenant import (
    GetLocationsForTenantRequest,
    GetLocationsForTenantResponse,
)

from app.extensions.base_command import AsyncBaseCommand
from app.services.locations.repositories.tenant_location_repository import TenantLocationRepository
from app.services.locations.schemas.find_or_create_location import (
    FindOrCreateLocationRequestDto,
    FindOrCreateTenantLocationResponseDto,
    TenantLocationMappingDto,
)
from app.services.locations.schemas.tenant_location import TenantLocationCreateFromUtility


class FindOrCreateTenantLocation(AsyncBaseCommand):
    def __init__(self, request_dto: FindOrCreateLocationRequestDto, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.tenant_location_repo = TenantLocationRepository(db_session=db_session)

    async def execute(self) -> FindOrCreateTenantLocationResponseDto:
        existing_locations = await self._get_existing_tenant_locations()

        utility_to_tenant_map = {loc.utility_location_id: loc.id for loc in existing_locations}

        missing_ids = set(self.request_dto.utility_location_ids) - utility_to_tenant_map.keys()

        if missing_ids:
            created_locations = await self._create_missing_tenant_locations(list(missing_ids))

            utility_to_tenant_map.update(
                {loc.utility_location_id: loc.id for loc in created_locations}
            )

        mappings = [
            TenantLocationMappingDto(
                utility_location_id=utility_location_id,
                tenant_location_id=tenant_location_id
            )
            for utility_location_id, tenant_location_id in utility_to_tenant_map.items()
        ]

        return FindOrCreateTenantLocationResponseDto(locations=mappings)

    async def _get_existing_tenant_locations(self) -> list:
        return await self.tenant_location_repo.get_tenant_locations_by_utility_ids(
            utility_location_ids=self.request_dto.utility_location_ids
        )

    async def _create_missing_tenant_locations(self, missing_ids: list[int]):
        utility_response = await self._get_locations_from_utility(missing_ids)

        create_dtos = [
            TenantLocationCreateFromUtility.model_validate({
                **location.to_dict(),
                "utility_location_id": location.id
            })
            for location in utility_response.locations
        ]

        return await self.tenant_location_repo.bulk_create_tenant_locations(create_dtos)

    async def _get_locations_from_utility(self, location_ids: list[int]) -> GetLocationsForTenantResponse:
        dto = GetLocationsForTenantRequest(
            tenant_id=self.request_dto.tenant_id,
            location_ids=location_ids
        )
        return await GetLocationsForTenant(request_dto=dto).run()
