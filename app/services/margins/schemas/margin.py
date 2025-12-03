from app.constants.enums.margin_enums import (
    MarginApplicability,
    MarginState,
    MarginType
)
from utility_app.constants.enums.global_enums import ServiceType
from app.extensions.base_schema import BaseSchema


class RateOwningEntity(BaseSchema):
    id: int
    name: str


class BaseMargin(BaseSchema):
    service_type: ServiceType
    margin_type: MarginType
    margin_applicability: MarginApplicability
    rate_owning_tenant_entity_ids: list[int] | None = None
    rate_type: str | None = None
    state: MarginState = MarginState.DRAFT


class MarginCreate(BaseMargin):
    pass


class MarginUpdate(BaseSchema):
    id: int
    service_type: ServiceType | None = None
    margin_type: MarginType | None = None
    margin_applicability: MarginApplicability | None = None
    rate_owning_tenant_entity_ids: list[int] | None = None
    rate_type: str | None = None
    state: MarginState | None = None


class MarginRead(BaseSchema):
    id: int
    service_type: ServiceType
    margin_type: MarginType
    margin_applicability: MarginApplicability
    rate_owning_tenant_entities: list[RateOwningEntity] | None = None
    rate_type: str | None = None
    state: MarginState

