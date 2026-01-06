from datetime import date, datetime, timedelta, timezone
from uuid import UUID

from pydantic import Field, field_validator
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import (
    CheckoutDefaultCurrency,
    CheckoutSourceType,
    CheckoutState,
    CheckoutType, CheckoutExpireAt,
)
from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization import OrganizationRead


class BaseCheckout(BaseSchema):
    organization_id: int
    organization_persona_id: int
    organization_user_id: int
    tenant_entity_id: int
    source_id: int
    source_type: CheckoutSourceType
    checkout_type: CheckoutType
    origin_location_id: int
    destination_location_id: int
    commodity_id: int
    primary_service: ServiceType
    additional_services: list[ServiceType] | None = None
    transit_time_days: int = 0
    expire_at: datetime = Field(
        default_factory=lambda:
        datetime.now(timezone.utc) + timedelta(hours=CheckoutExpireAt.expire_at_in_hours.value)
    )
    currency: CheckoutDefaultCurrency = CheckoutDefaultCurrency.USD
    is_shared: bool = False


class CheckoutCreate(BaseCheckout):
    state: CheckoutState = CheckoutState.ACTIVE


class CheckoutUpdate(BaseSchema):
    checkout_type: CheckoutType | None = None
    transit_time_days: int | None = None
    expire_at: str | date | None = None
    currency: str | None = None
    state: CheckoutState | None = None

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.upper()

    @field_validator("expire_at", mode="before")
    @classmethod
    def parse_expire_at(cls, v):
        if isinstance(v, str):
            try:
                return date.fromisoformat(v)
            except ValueError:
                raise ValueError("expire_at must be in YYYY-MM-DD format")
        return v


class CheckoutRead(BaseCheckout):
    id: int
    reference_id: UUID
    serial_id: int
    state: CheckoutState


class CheckoutReadWithOrganization(CheckoutRead):
    organization: OrganizationRead


class CheckoutReadWithChargesAndRoutes(CheckoutRead):
    charges: list = Field(alias="service_charges")
    routes: list = []
