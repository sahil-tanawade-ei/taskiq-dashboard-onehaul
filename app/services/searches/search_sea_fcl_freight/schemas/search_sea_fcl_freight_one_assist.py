from datetime import datetime
from typing import Union

from utility_app.constants.enums.global_enums import ServiceTerm

from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightOneAssistState
from app.extensions.base_schema import BaseSchema


class BaseSearchSeaFclFreightOneAssist(BaseSchema):
    search_id: int
    sailing_from_date: datetime | None = None
    service_term: ServiceTerm | None = None
    container_type: str | None = None
    containers_attributes: list | None = None
    max_weight_per_container: float | None = None
    volume_commitment: float | None = None
    commodity_id: int | None = None


class SearchSeaFclFreightOneAssistCreate(BaseSearchSeaFclFreightOneAssist):
    state: SearchSeaFclFreightOneAssistState = SearchSeaFclFreightOneAssistState.ACTIVE

class SearchSeaFclFreightOneAssistUpdate(BaseSchema):
    id: int
    sailing_from_date: datetime | None = None
    service_term: ServiceTerm | None = None
    container_type: str | None = None
    containers_attributes: list | None = None
    max_weight_per_container: float | None = None
    volume_commitment: float | None = None
    commodity_id: int | None = None
    state: SearchSeaFclFreightOneAssistState | None = None


class SearchSeaFclFreightOneAssistRead(BaseSearchSeaFclFreightOneAssist):
    id: int

