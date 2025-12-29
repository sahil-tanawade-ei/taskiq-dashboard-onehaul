from datetime import datetime, timezone, timedelta, date
from uuid import UUID

from pydantic import Field
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutSourceType, CheckoutType, CheckoutState, CheckoutExpireAt
from app.extensions.base_schema import BaseSchema
from app.services.organization.models.organization import Organization
from app.services.organization.schemas.organization import OrganizationRead
from app.services.organization.schemas.organization_user import OrganizationUserRead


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
    remarks: str | None = None


class CheckoutCreate(BaseCheckout):
    state: CheckoutState = CheckoutState.ACTIVE


class CheckoutRead(BaseCheckout):
    id: int
    reference_id: UUID
    state: CheckoutState

class CheckoutReadWithOrganizationAndUser(CheckoutRead):
    organization: OrganizationRead
    organization_user: OrganizationUserRead


class CheckoutReadWithChargesAndRoutes(CheckoutRead):
    charges: list = Field(alias="service_charges")
    routes: list = []
