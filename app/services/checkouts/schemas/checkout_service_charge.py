from pydantic import computed_field, Field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead


class BaseCheckoutServiceCharge(BaseSchema):
    checkout_id: int
    service_type: ServiceType | None = None
    service_id: int | None = None
    charge_code: str
    includes_charge_codes: list[str] = []
    currency: str
    unit: str
    value: float = 0.0


class CheckoutServiceChargeCreate(BaseCheckoutServiceCharge):
    state: CheckoutServiceChargeState = CheckoutServiceChargeState.ACTIVE


class CheckoutServiceChargeRead(BaseCheckoutServiceCharge):
    id: int
    state: CheckoutServiceChargeState


class CheckoutServiceChargeReadWithChargeDetail(CheckoutServiceChargeRead):
    charge_detail: TenantChargeCodeSummaryRead = Field(default=None, exclude=True)

    @computed_field
    def charge_name(self) -> str:
        return self.charge_detail.name


class CheckoutServiceChargeReadSummary(BaseSchema):
    service_type: ServiceType | None = None
    charge_code: str
    currency: str
    unit: str
    value: float = 0.0
