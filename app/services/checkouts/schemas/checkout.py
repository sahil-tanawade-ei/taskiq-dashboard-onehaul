from datetime import datetime, timezone, timedelta, date
from uuid import UUID

from pydantic import Field, field_validator
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutSourceType, CheckoutType, CheckoutState, CheckoutExpireAt, \
    CheckoutDefaultCurrency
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
    expire_at: datetime = datetime.now(timezone.utc) + timedelta(days=CheckoutExpireAt.expire_at_in_days.value)
    preferred_sailing_date: date | None = None
    currency: str = CheckoutDefaultCurrency.USD
    remarks: str | None = None


class CheckoutCreate(BaseCheckout):
    state: CheckoutState = CheckoutState.ACTIVE


class CheckoutUpdate(BaseSchema):
    checkout_type: CheckoutType | None = None
    transit_time_days: int | None = None
    expire_at: datetime | None = None
    preferred_sailing_date: date | None = None
    currency: str | None = None
    remarks: str | None = None
    state: CheckoutState | None = None

    @field_validator("currency", mode="before")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return value.upper()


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
