from __future__ import annotations

from datetime import datetime

from app.constants.enums.rms_enums import SeaFclFreightRateTransportationMode
from app.constants.enums.search_haulage_fcl_freight import SearchHaulageFclFreightState
from app.extensions.base_schema import BaseSchema
from app.services.searches.schemas.search_service_charge_schema import SearchServicesChargeRead


class SearchHaulageFclFreightServiceBase(BaseSchema):
    origin_location_id: int | None = None
    destination_location_id: int | None = None

    primary_service_id: int | None = None
    primary_service_type: str | None = None

    transportation_leg: int | None = None

    transportation_mode: SeaFclFreightRateTransportationMode | None = None
    applicability: str | None = None

    total_amount: float | None = None
    total_amount_currency: str | None = None
    container_size: str
    containers_count: int | None = None
    container_type: str | None = None
    is_primary_service: bool | None = None
    included_in_primary_service: bool | None = False
    container_size: str | None = None

    all_services_total_amount: float | None = None
    all_services_total_amount_currency: str | None = None
    operator_id: int | None = None
    service_provider_id: int | None = None


class SearchHaulageFclFreightServiceCreate(SearchHaulageFclFreightServiceBase):
    state: SearchHaulageFclFreightState | None = SearchHaulageFclFreightState.ACTIVE


class SearchHaulageFclFreightServiceUpdate(SearchHaulageFclFreightServiceBase):
    id: int
    state: SearchHaulageFclFreightState | None = None



class SearchHaulageFclFreightServiceRead(SearchHaulageFclFreightServiceBase):
    id: int

    created_at: datetime | None = None
    updated_at: datetime | None = None


class SearchHaulageFclFreightServiceWithCharges(SearchHaulageFclFreightServiceRead):
    charges: list[SearchServicesChargeRead] = []
