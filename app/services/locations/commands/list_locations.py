from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import BaseCommand
from app.services.locations.models.location import Location
from app.services.locations.repositories.location_repository import LocationRepository
from app.services.locations.schemas.list_locations import ListLocationsRequestDto, ListLocationsResponseDto, \
    DirectFilterFields, IndirectFilterFields


class ListLocations(BaseCommand):
    def __init__(self, request_dto: ListLocationsRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.location_repo = LocationRepository(db_session=db_session)

    async def execute(self) -> ListLocationsResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(Location)

        query = self.location_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.location_repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.location_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.location_repo.apply_sorting(query, sort_by, sort_order)

        locations = await self.location_repo.execute_query(query=query)

        return ListLocationsResponseDto(
            data=self._serialize_locations(locations),
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def _serialize_locations(locations) -> list[dict[str, Any]]:
        return [
            {
                "id": l.id,
                "name": l.name,
                "display_name": l.display_name,
                "location_icon": l.location_icon,
                "type": l.type,
                "facility_type": l.facility_type,
                "latitude": l.latitude,
                "longitude": l.longitude,
                "country_code": l.country_code,
                "mobile_country_code": l.mobile_country_code,
                "continent_id": l.continent_id,
                "country_id": l.country_id,
                "region_id": l.region_id,
                "sub_region_id": l.sub_region_id,
                "locality_id": l.locality_id,
                "sub_locality_id": l.sub_locality_id,
                "postal_code": l.postal_code,
                "unlo_code": l.unlo_code,
                "iata_code": l.iata_code,
                "time_zone": l.time_zone
            }
            for l in locations
        ]
