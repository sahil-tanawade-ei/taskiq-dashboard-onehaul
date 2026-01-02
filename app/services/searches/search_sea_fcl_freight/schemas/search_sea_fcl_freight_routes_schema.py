from utility_app.constants.enums.charge_code_enums import ChargeCodeApplicability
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
    sequence: int | None = None
    is_point_service: bool | None = False
    applicability: ChargeCodeApplicability | None = None


class SearchSeaFclFreightRoutesCreate(SearchSeaFclFreightRoutesBaseSchema):
    state: SearchSeaFclFreightRouteState | None = SearchSeaFclFreightRouteState.ACTIVE


class SearchSeaFclFreightRoutesUpdate(SearchSeaFclFreightRoutesBaseSchema):
    id: int
    state: SearchSeaFclFreightRouteState | None = None


class SearchSeaFclFreightRoutesRead(SearchSeaFclFreightRoutesBaseSchema):
    id: int
    state: SearchSeaFclFreightRouteState


class SearchSeaFclFreightRoutesSummary(SearchSeaFclFreightRoutesBaseSchema):
    origin_location: TenantLocationRead | None = None
    destination_location: TenantLocationRead | None = None
    service_type: ServiceType
    is_rate_added: bool | None = False
    applicability: ChargeCodeApplicability | None = None
    destination_services: list[ServiceType] | None = []
    origin_services: list[ServiceType] | None = []
