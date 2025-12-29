from pydantic import computed_field, Field
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.extensions.base_schema import BaseSchema
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeSummaryRead
from app.utils.currency_conversion import get_converted_amount


class BaseCheckoutServiceCharge(BaseSchema):
    service_type: ServiceType | None = None
    service_id: int | None = None
    charge_code: str
    includes_charge_codes: list[str] = []
    currency: str
    unit: str
    value: float = 0.0
    is_deletable: bool = False


class CheckoutServiceChargeCreate(BaseCheckoutServiceCharge):
    checkout_id: int
    state: CheckoutServiceChargeState = CheckoutServiceChargeState.ACTIVE


class CheckoutServiceChargeCreateWithoutCheckoutId(BaseCheckoutServiceCharge):
    state: CheckoutServiceChargeState = CheckoutServiceChargeState.ACTIVE


class CheckoutServiceChargeRead(BaseCheckoutServiceCharge):
    id: int
    checkout_id: int
    state: CheckoutServiceChargeState


class CheckoutServiceChargeReadWithChargeDetail(CheckoutServiceChargeRead):
    charge_detail: TenantChargeCodeSummaryRead = Field(default=None, exclude=True)
    amount_in_given_currency: float = 0.0

    @computed_field
    def charge_name(self) -> str:
        return self.charge_detail.name

    async def calculate_amount_in_currency(self, db_session: AsyncSession, target_currency: str) -> None:
        if self.currency and target_currency and self.value:
            converted_amount = await get_converted_amount(
                db_session=db_session,
                amount=self.value,
                from_currency=self.currency,
                to_currency=target_currency,
            )
            self.amount_in_given_currency = converted_amount
        else:
            self.amount_in_given_currency = 0.0


class CheckoutServiceChargeReadSummary(BaseSchema):
    service_type: ServiceType | None = None
    charge_code: str
    currency: str
    unit: str
    value: float = 0.0
