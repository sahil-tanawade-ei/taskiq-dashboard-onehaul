from datetime import datetime

from pydantic import Field, computed_field
from utility_app.constants.enums.global_enums import ServiceTerm

from app.constants.enums.search_enums import SearchSeaFclFreightRequirementState
from app.extensions.base_schema import BaseSchema
from app.services.searches.schemas.search_schema import SearchCreate
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
)


class RequirementContainerObject(BaseSchema):
    id: int
    containers_count: int
    container_size: str


class CreateSearchSeaFclFreightRequirementRequest(BaseSchema):
    search_id: int | None = None
    service_term: ServiceTerm
    origin_location_id1: int = Field(..., exclude=True)
    origin_location_id2: int | None = Field(default=None, exclude=True)
    origin_location_id3: int | None = Field(default=None, exclude=True)
    search_details: SearchCreate | None = None
    destination_location_id1: int = Field(..., exclude=True)
    destination_location_id2: int | None = Field(default=None, exclude=True)
    destination_location_id3: int | None = Field(default=None, exclude=True)
    containers_attributes: list[RequirementContainerObject]
    state: SearchSeaFclFreightRequirementState | None = SearchSeaFclFreightRequirementState.ACTIVE

    commodity_id: int
    validity_start: datetime | None = None
    validity_end: datetime | None = None

    @computed_field
    def origin_location_id(self) -> int:
        return self.origin_location_id1

    @computed_field
    def origin_leg1_location_id(self) -> int | None:
        if self.origin_location_id3 is not None:
            return self.origin_location_id2
        return None

    @computed_field
    def origin_main_port_id(self) -> int:
        if self.origin_location_id2 is None and self.origin_location_id3 is None:
            return self.origin_location_id1
        if self.origin_location_id2 is not None and self.origin_location_id3 is None:
            return self.origin_location_id2

        return self.origin_location_id3

    @computed_field
    def destination_location_id(self) -> int:
        return self.destination_location_id1

    @computed_field
    def destination_leg1_location_id(self) -> int | None:
        if self.destination_location_id3 is not None:
            return self.destination_location_id2
        return None

    @computed_field
    def destination_main_port_id(self) -> int:
        if self.destination_location_id2 is None and self.destination_location_id3 is None:
            return self.destination_location_id1
        if self.destination_location_id2 is not None and self.destination_location_id3 is None:
            return self.destination_location_id2

        return self.destination_location_id3


class CreateSearchSeaFclFreightRequirementResponse(SearchSeaFclFreightRequirementRead):
    id: int
    search_id: int
