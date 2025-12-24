from pydantic import Field, computed_field
from utility_app.constants.enums.global_enums import ServiceType, TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServiceRateSourceType,
    SeaFclFreightRateServiceState,
    SeaFclFreightRateTransportationMode,
)
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import (
    TenantChargeCodeSummaryRead,
)
from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate_charge import (
    SeaFclFreightRateChargeRead,
    SeaFclFreightRateChargeReadWithCharge,
)


# =============================== Base & Create Schemas =================================

class BaseSeaFclFreightRateService(BaseSchema):
    sea_fcl_freight_rate_id: int
    sea_fcl_freight_rate_version_id: int
    service_type: ServiceType
    applicability: SeaFclFreightRateServiceApplicableAt | None = None
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_id: int | None = None
    transportation_leg: int | None = None
    transportation_mode: SeaFclFreightRateTransportationMode | None = None


class SeaFclFreightRateServiceCreate(BaseSeaFclFreightRateService):
    state: SeaFclFreightRateServiceState = SeaFclFreightRateServiceState.ACTIVE
    rate_source_type: SeaFclFreightRateServiceRateSourceType = SeaFclFreightRateServiceRateSourceType.MANUAL_INPUT


# =============================== Read Schemas =================================

class SeaFclFreightRateServiceRead(BaseSeaFclFreightRateService):
    id: int
    state: SeaFclFreightRateServiceState
    rate_source_type: SeaFclFreightRateServiceRateSourceType


class SeaFclFreightRateServiceReadSummary(BaseSchema):
    id: int
    service_type: ServiceType
    applicability: SeaFclFreightRateServiceApplicableAt
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_type: SeaFclFreightRateServiceRateSourceType
    rate_source_id: int | None = None
    transportation_leg: int | None = None
    transportation_mode: SeaFclFreightRateTransportationMode | None = None
    service_sort_key: str | None = None

    @computed_field
    def service_name(self) -> str | None:
        key = f"{self.service_type}"

        if self.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            return key
        elif self.service_type == ServiceType.PORT_AND_TERMINAL.value:
            return f"{self.applicability}-{key}"
        elif self.service_type == ServiceType.DOCUMENTS_AND_ADMIN.value:
            return f"{self.applicability}-{key}"
        elif self.service_type == ServiceType.HAULAGE_FREIGHT.value:
            return f"{self.applicability}-{key}-l{self.transportation_leg}-{self.transportation_mode}"
        else:
            return None

    @computed_field
    def is_mandatory(self) -> bool:
        if self.service_type == ServiceType.SEA_FCL_FREIGHT.value:
            return True

        if self.service_type == ServiceType.HAULAGE_FREIGHT.value:
            return True

        trade_type = self._ctx.get('trade_type')

        if trade_type is None:
            return False

        if trade_type == TradeType.BOTH.value:
            return True

        if (trade_type == TradeType.EXPORT.value and
                self.applicability == SeaFclFreightRateServiceApplicableAt.ORIGIN.value):
            return True

        if (trade_type == TradeType.IMPORT.value and
                self.applicability == SeaFclFreightRateServiceApplicableAt.DESTINATION.value):
            return True

        return False


class SeaFclFreightRateServiceReadSummaryWithCharges(SeaFclFreightRateServiceReadSummary):
    sea_fcl_freight_rate_charges: list[SeaFclFreightRateChargeRead] | None = Field(..., alias='charges')
    mandatory_charges: list[TenantChargeCodeSummaryRead] | None = None


class SeaFclFreightRateServiceReadSummaryWithChargesSummary(SeaFclFreightRateServiceReadSummary):
    sea_fcl_freight_rate_charges: list[SeaFclFreightRateChargeReadWithCharge] | None = Field(..., alias='charges')
    mandatory_charges: list[TenantChargeCodeSummaryRead] | None = None


# =============================== Update Schemas =================================

class SeaFclFreightRateServiceUpdate(BaseSchema):
    id: int
    payment_term: SeaFclFreightRateServicePaymentTerm | None = None
    rate_source_type: SeaFclFreightRateServiceRateSourceType | None = None
    sea_fcl_freight_rate_version_id: int | None = None
    rate_source_id: int | None = None
