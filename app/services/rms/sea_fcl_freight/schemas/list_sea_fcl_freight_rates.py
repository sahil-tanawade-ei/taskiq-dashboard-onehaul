from datetime import datetime

from pydantic import Field, computed_field
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType, TradeType

from app.constants.enums.rms_enums import (
    RateAdditionMode,
    RateSource,
    SeaFclFreightRateChargeState,
    SeaFclFreightRateMovementType,
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateState,
    SeaFclFreightRateTransportationMode,
    SeaFclFreightRateValidityBasis,
)
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.commodities.schemas.tenant_commodities import TenantCommodityReadSummary
from app.services.containers.schemas.tenant_container import TenantContainerReadSummary
from app.services.locations.schemas.tenant_location import ListTenantLocationRead
from app.services.operators.schemas.tenant_operator import TenantOperatorReadSummary
from app.services.rms.schemas.rate_detail import RateDetailReadSummary
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_service import (
    SeaFclFreightRateServiceReadSummaryWithCharges,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_version import (
    SeaFclFreightRateVersionRead,
    SeaFclFreightRateVersionValidities,
)
from app.services.users.schemas.user_schema import UserReadSummary
from app.utils.currency_conversion import get_converted_amount


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    serial_id: int | list[int] | None = None
    rate_detail_id: int | list[int] | None = None
    rate_addition_mode: RateAdditionMode | None = None

    origin_location_id: int | list[int] | None = None
    origin_leg1_location_id: int | list[int] | None = None
    origin_main_port_id: int | list[int] | None = None

    destination_main_port_id: int | list[int] | None = None
    destination_leg1_location_id: int | list[int] | None = None
    destination_location_id: int | list[int] | None = None

    origin_transportation_mode1: SeaFclFreightRateTransportationMode | list[
        SeaFclFreightRateTransportationMode] | None = None
    origin_transportation_mode2: SeaFclFreightRateTransportationMode | list[
        SeaFclFreightRateTransportationMode] | None = None
    destination_transportation_mode1: SeaFclFreightRateTransportationMode | list[
        SeaFclFreightRateTransportationMode] | None = None
    destination_transportation_mode2: SeaFclFreightRateTransportationMode | list[
        SeaFclFreightRateTransportationMode] | None = None
    movement_type: SeaFclFreightRateMovementType | list[SeaFclFreightRateMovementType] | None = None
    movement_via_location_id: int | list[int] | None = None
    trade_type: TradeType | list[TradeType] | None = None
    operator_id: int | list[int] | None = None
    commodity_id: int | list[int] | None = None
    container_id: int | list[int] | None = None
    organization_id: int | list[int] | None = None
    organization_user_id: int | None = None
    state: SeaFclFreightRateState | list[SeaFclFreightRateState] | None = None


class RequestValidityOverlap(BaseSchema):
    validity_start_date: datetime
    validity_end_date: datetime


class AdditionOverlap(BaseSchema):
    addition_start_date: datetime
    addition_end_date: datetime


class SourceValidationOverlap(BaseSchema):
    source_validity_start_date: datetime
    source_validity_end_date: datetime


class ServiceFilter(BaseSchema):
    service_type: ServiceType
    applicability: SeaFclFreightRateServiceApplicableAt


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None
    except_ids: list[int] | None = None
    validity_overlap: RequestValidityOverlap | None = None
    addition_overlap: AdditionOverlap | None = None
    source_validation_overlap: SourceValidationOverlap | None = None
    services: list[ServiceFilter] | None = None
    rate_source: RateSource | None = None
    validity_basis: SeaFclFreightRateValidityBasis | None = None
    added_by_user_id: int | None = None
    procuring_entity_id: int | None = None
    procured_by_user_id: int | None = None
    origin_id: int | list[int] | None = None
    destination_id: int | list[int] | None = None
    rate_addition_mode: RateAdditionMode | None = None
    rate_source_id: str | None = None
    movement_via_location_ids: int | list[int] | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListSeaFclFreightRateRequest(BaseListRequestDto):
    page_limit: int = 10
    filters: AllFilterFields | None = None
    current_entity_id: int | None = None


class ListSeaFclFreightRateTotalPriceRead(BaseSchema):
    total_price: float
    currency: str | None = None
    unit: str = "per_container"


class ListSeaFclFreightRateRead(BaseSchema):
    id: int
    serial_id: int
    rate_detail_id: int
    state: SeaFclFreightRateState
    # Origin (internal vs computed)
    origin_location_raw: ListTenantLocationRead = Field(..., alias="origin_location", exclude=True)
    origin_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    origin_leg1_location: ListTenantLocationRead | None = None
    origin_transportation_mode2: SeaFclFreightRateTransportationMode | None = None
    origin_main_port: ListTenantLocationRead | None = None

    # Destination (internal vs computed)
    destination_location_raw: ListTenantLocationRead = Field(..., alias="destination_location", exclude=True)
    destination_main_port: ListTenantLocationRead | None = None
    destination_transportation_mode1: SeaFclFreightRateTransportationMode | None = None
    destination_leg1_location: ListTenantLocationRead | None = None
    destination_transportation_mode2: SeaFclFreightRateTransportationMode | None = None

    operator: TenantOperatorReadSummary
    commodity: TenantCommodityReadSummary
    container: TenantContainerReadSummary
    movement_type: str | None = None
    movement_via_location: ListTenantLocationRead | None = None
    movement_via_locations: list[ListTenantLocationRead] | None = None

    current_rate_services: list[SeaFclFreightRateServiceReadSummaryWithCharges] = Field(
        default_factory=list, alias="services"
    )
    current_rate_version: SeaFclFreightRateVersionRead = Field(..., exclude=True)
    rate_detail: RateDetailReadSummary = Field(..., exclude=True)
    total_freight_price: ListSeaFclFreightRateTotalPriceRead | None = None
    total_price: ListSeaFclFreightRateTotalPriceRead | None = None
    updated_at: datetime | None = None

    # --- Computed fields ---

    @computed_field
    def origin_location(self) -> ListTenantLocationRead | None:
        if self.origin_location_raw != self.origin_main_port:
            return self.origin_location_raw
        return None

    @computed_field
    def destination_location(self) -> ListTenantLocationRead | None:
        if self.destination_location_raw != self.destination_main_port:
            return self.destination_location_raw
        return None

    @computed_field
    def origin_seaport(self) -> ListTenantLocationRead:
        return self.origin_main_port

    @computed_field
    def destination_seaport(self) -> ListTenantLocationRead:
        return self.destination_main_port

    @computed_field
    def version_number(self) -> float:
        return self.current_rate_version.version_number

    @computed_field
    def rate_validities(self) -> SeaFclFreightRateVersionValidities | None:
        return (
            SeaFclFreightRateVersionValidities.model_validate(self.current_rate_version)
            if self.current_rate_version else None
        )

    async def get_total_freight_price(self, db_session: AsyncSession) -> ListSeaFclFreightRateTotalPriceRead | None:
        main_currency = "USD"
        freight_services = [
            s for s in self.current_rate_services
            if s.service_type == ServiceType.SEA_FCL_FREIGHT.value
        ]
        if not freight_services:
            return None
        charges = freight_services[0].sea_fcl_freight_rate_charges

        total = 0
        for c in charges:
            if c and c.state == SeaFclFreightRateChargeState.ACTIVE.value and not c.is_included:
                converted_amount = await get_converted_amount(
                    db_session,
                    c.value,
                    c.currency,
                    main_currency
                )
                total += converted_amount

        return ListSeaFclFreightRateTotalPriceRead(total_price=total, currency=main_currency)

    async def get_total_price(self, db_session: AsyncSession) -> ListSeaFclFreightRateTotalPriceRead:
        main_currency = "USD"

        total = 0

        for service in self.current_rate_services:
            for charge in service.sea_fcl_freight_rate_charges:
                if (
                        charge
                        and charge.state == SeaFclFreightRateChargeState.ACTIVE.value
                        and not charge.is_included
                ):
                    converted_amount = await get_converted_amount(
                        db_session,
                        charge.value,
                        charge.currency,
                        main_currency
                    )
                    total += converted_amount

        return ListSeaFclFreightRateTotalPriceRead(total_price=total, currency=main_currency)

    @computed_field
    def added_by_user(self) -> UserReadSummary:
        return self.rate_detail.added_by_user

    @computed_field
    def rate_addition_mode(self) -> str:
        return self.rate_detail.rate_addition_mode


class ListSeaFclFreightRateResponse(BaseListResponseDto):
    data: list[ListSeaFclFreightRateRead] = []
