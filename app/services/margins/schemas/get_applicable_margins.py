from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.margin_enums import MarginAttributeState, MarginType, RateType
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginReadSummary
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabRead


class GetApplicableMarginsRequest(BaseSchema):
    service_type: ServiceType
    rate_type: RateType
    margin_type: MarginType
    tenant_entity_id: int | None = None


class MarginAttributeWithDetails(BaseSchema):
    id: int
    state: MarginAttributeState
    margin_attribute_value: MarginAttributeValueRead | None = None
    margin_slabs: list[MarginSlabRead]


class MarginResponse(MarginReadSummary):
    margin_attributes: list[MarginAttributeWithDetails]


class GetApplicableMarginsResponse(BaseSchema):
    margin: MarginResponse | None = None

