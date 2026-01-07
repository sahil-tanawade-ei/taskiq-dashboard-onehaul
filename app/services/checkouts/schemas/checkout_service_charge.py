from pydantic import Field, computed_field, field_validator, model_validator
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.charge_code_enums import CommonChargeCodes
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
    buy_price: float = 0.0
    quantity: int = 1
    base_margin: float = 0.0
    base_margin_currency: str | None = None
    general_margin: float = 0.0
    general_margin_currency: str | None = None
    unit_price_pre_demand: float = 0.0
    demand_margin: float = 0.0
    demand_margin_currency: str | None = None
    is_deletable: bool = False

    @model_validator(mode="after")
    def set_unit_price_default(self) -> "BaseCheckoutServiceCharge":
        if self.unit_price_pre_demand == 0.0:
            self.unit_price_pre_demand = self.buy_price
        return self

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.upper()

    @field_validator("demand_margin_currency", mode="before")
    @classmethod
    def normalize_demand_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.upper()


class CheckoutServiceChargeCreate(BaseCheckoutServiceCharge):
    checkout_id: int
    state: CheckoutServiceChargeState = CheckoutServiceChargeState.ACTIVE


class CheckoutServiceChargeRead(BaseCheckoutServiceCharge):
    id: int
    checkout_id: int
    state: CheckoutServiceChargeState


class CheckoutServiceChargeReadWithChargeDetail(CheckoutServiceChargeRead):
    charge_detail: TenantChargeCodeSummaryRead = Field(default=None, exclude=True)
    total_price: float = 0.0
    total_price_in_checkout_currency: float = 0.0
    per_unit_price_in_checkout_currency: float = 0.0

    @computed_field
    def is_common_charge(self) -> bool:
        return self.unit in CommonChargeCodes._value2member_map_

    @computed_field
    def charge_name(self) -> str:
        return self.charge_detail.name

    async def calculate_total_price(self, db_session: AsyncSession) -> None:
        if self.currency and self.demand_margin_currency:
            converted_demand_margin = await get_converted_amount(
                db_session=db_session,
                amount=self.demand_margin,
                from_currency=self.demand_margin_currency,
                to_currency=self.currency,
            )

            self.total_price = (self.unit_price_pre_demand + converted_demand_margin) * self.quantity

        else:
            self.total_price = self.unit_price_pre_demand * self.quantity

    async def calculate_amount_in_currency(self, db_session: AsyncSession, target_currency: str) -> None:
        if self.currency and target_currency:
            converted_amount = await get_converted_amount(
                db_session=db_session,
                amount=self.total_price,
                from_currency=self.currency,
                to_currency=target_currency,
            )
            self.total_price_in_checkout_currency = converted_amount
        else:
            self.total_price_in_checkout_currency = 0.0

    async def per_unit_price_in_currency(self, db_session: AsyncSession, target_currency: str) -> None:
        if self.currency and self.demand_margin_currency:
            converted_demand_margin = await get_converted_amount(
                db_session=db_session,
                amount=self.demand_margin,
                from_currency=self.demand_margin_currency,
                to_currency=self.currency,
            )

            unit_price = self.unit_price_pre_demand + converted_demand_margin
        else:
            unit_price = self.unit_price_pre_demand

        self.per_unit_price_in_checkout_currency = await get_converted_amount(
            db_session=db_session,
            amount=unit_price,
            from_currency=self.currency,
            to_currency=target_currency,
        )


class CheckoutServiceChargeUpdate(BaseSchema):
    demand_margin: float | None = None
    demand_margin_currency: str | None = None

    @field_validator("demand_margin_currency", mode="before")
    @classmethod
    def normalize_demand_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.upper()
