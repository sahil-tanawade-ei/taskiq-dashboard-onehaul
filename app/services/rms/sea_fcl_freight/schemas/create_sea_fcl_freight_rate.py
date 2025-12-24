from pydantic import Field, computed_field
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateTransportationMode,
    TripType,
)
from app.extensions.base_schema import BaseSchema
from app.services.tenant.schemas.tenant_schema import TenantRead


class CreateSeaFreightRateRequest(BaseSchema):
    rate_detail_id: int
    movement_type: SeaFclFreightRateMovementType
    movement_via_location_id: int | None = None
    origin_location_id1: int = Field(..., exclude=True)
    origin_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    origin_trip_type_mode1: TripType | None = None
    origin_location_id2: int | None = Field(default=None, exclude=True)
    origin_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    origin_trip_type_mode2: TripType | None = None
    origin_location_id3: int | None = Field(default=None, exclude=True)

    destination_location_id1: int = Field(..., exclude=True)
    movement_via_location_ids: list[int] | None = None
    destination_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    destination_trip_type_mode1: TripType | None = None
    destination_location_id2: int | None = Field(default=None, exclude=True)
    destination_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    destination_trip_type_mode2: TripType | None = None
    destination_location_id3: int | None = Field(default=None, exclude=True)
    rate_source_id: str | None = None
    operator_id: int
    commodity_id: int
    container_id: int
    container_type: str | None = None
    trade_type: TradeType
    with_services: bool = True
    remarks: str | None = Field(default=None, exclude=True)
    current_tenant: TenantRead | None = None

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

    @computed_field
    def is_origin_haulage_leg_1(self) -> bool:
        return self.origin_location_id2 is not None

    @computed_field
    def is_origin_haulage_leg_2(self) -> bool:
        return self.origin_location_id3 is not None

    @computed_field
    def is_destination_haulage_leg_1(self) -> bool:
        return self.destination_location_id2 is not None

    @computed_field
    def is_destination_haulage_leg_2(self) -> bool:
        return self.destination_location_id3 is not None


class CreateSeaFreightRateResponse(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
    current_version_id: int
