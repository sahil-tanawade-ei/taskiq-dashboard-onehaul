from pydantic import Field, computed_field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType

from app.extensions.base_schema import BaseSchema


class TenantLocationIdSchema(BaseSchema):
    id: int
    utility_location_id: int | None = None


class BaseTenantLocation(BaseSchema):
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


class TenantLocationCreate(BaseTenantLocation):
    pass


class TenantLocationRead(BaseTenantLocation):
    id: int
    utility_location_id: int | None = None


class TenantLocationCreateFromUtility(BaseSchema):
    name: str
    display_name: str
    type: LocationType
    facility_type: LocationFacilityType | None = None
    latitude: float | None = None
    longitude: float | None = None
    country_code: str | None = None
    mobile_country_code: str | None = None
    postal_code: str | None = None
    unlo_code: str | None = None
    iata_code: str | None = None
    time_zone: str | None = None
    location_icon: str | None = None
    utility_location_id: int


class TenantLocationReadSummary(TenantLocationIdSchema):
    name: str
    display_name: str
    type: LocationType
    country_code: str | None = None
    facility_type: LocationFacilityType | None = None
    # country_flag: str = "https://cdn.onehaul.io/statics/countries/ind.svg"

    @computed_field
    def country_flag(self) -> str:
        if self.country_code == 'AE':
            return "https://cdn.onehaul.io/statics/countries/are.svg"
        if self.country_code == 'GB':
            return "https://cdn.onehaul.io/statics/countries/gbr.svg"
        if self.country_code == 'US':
            return "https://cdn.onehaul.io/statics/countries/usa.svg"
        return "https://cdn.onehaul.io/statics/countries/ind.svg"


class ListTenantLocationRead(TenantLocationIdSchema):
    type: LocationType
    facility_type: LocationFacilityType | None = None
    postal_code: str | None = None
    name: str
    display_name: str
    unlo_code: str | None = None
    country_code: str | None = None
    location_icon: str | None = None
    region: TenantLocationReadSummary | None = Field(default=None, exclude=True)
    sub_region: TenantLocationReadSummary | None = Field(default=None, exclude=True)
    country: TenantLocationReadSummary | None = None

    @computed_field
    @property
    def region_display_code(self) -> str | None:
        # return self.region.display_code if self.region else None
        return "REX"

    @computed_field
    @property
    def sub_region_display_name(self) -> str | None:
        return self.sub_region.display_name if self.sub_region else 'Ex Sub Region'
