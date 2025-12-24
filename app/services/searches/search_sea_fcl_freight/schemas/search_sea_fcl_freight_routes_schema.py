from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightRouteState
from app.extensions.base_schema import BaseSchema
from app.services.locations.schemas.tenant_location import TenantLocationRead


class SearchSeaFclFreightRoutesBaseSchema(BaseSchema):
    rate_card_id: int
    origin_location_id: int
    destination_location_id: int | None = None
    service_id: int | None = None
    service_type: ServiceType
    sequence: int
    is_point_service: bool | None = False


class SearchSeaFclFreightRoutesCreate(SearchSeaFclFreightRoutesBaseSchema):
    state: SearchSeaFclFreightRouteState | None = SearchSeaFclFreightRouteState.ACTIVE


class SearchSeaFclFreightRoutesUpdate(SearchSeaFclFreightRoutesBaseSchema):
    id: int
    state: SearchSeaFclFreightRouteState | None = None


class SearchSeaFclFreightRoutesRead(SearchSeaFclFreightRoutesBaseSchema):
    id: int
    state: SearchSeaFclFreightRouteState


class SearchSeaFclFreightRoutesSummary(SearchSeaFclFreightRoutesBaseSchema):
    origin_location: TenantLocationRead
    destination_location: TenantLocationRead | None = None
    display_services: list[ServiceType] | None = None
    is_rate_added: bool | None = False