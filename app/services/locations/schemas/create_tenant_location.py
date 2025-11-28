from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

from app.extensions.base_schema import BaseSchema


class CreateLocationRequestDto(BaseSchema):
    name: str
    display_name: str
    type: LocationType
    facility_type: LocationFacilityType | None = None
    latitude: float | None = None
    longitude: float | None = None
    country_code: str | None = None
    mobile_country_code: str | None = None
    continent_id: int | None = None
    country_id: int | None = None
    region_id: int | None = None
    sub_region_id: int | None = None
    locality_id: int | None = None
    sub_locality_id: int | None = None
    city_id: int | None = None
    postal_code: str | None = None
    unlo_code: str | None = None
    iata_code: str | None = None
    time_zone: str | None = None
    location_icon: str | None = None
    cluster_location_types: list[str] | None = None
    cluster_type: str | None = None
    tags: str | list[str] | None = None
    ascii_name: str | None = None
    tenant_entity_ids: list[int] | None = None
