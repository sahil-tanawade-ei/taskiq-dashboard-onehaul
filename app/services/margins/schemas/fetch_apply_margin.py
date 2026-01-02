from app.constants.enums.margin_enums import MarginType, MarginAttributeState
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginReadSummary
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabRead


class FetchApplyMarginRequest(BaseSchema):
    margin_type: MarginType
    entity_id: int | None = None


class MarginAttributeWithDetails(BaseSchema):
    id: int
    state: MarginAttributeState
    margin_attribute_value: MarginAttributeValueRead | None = None
    margin_slabs: list[MarginSlabRead]


class FetchApplyMarginResponse(MarginReadSummary):
    margin_attributes: list[MarginAttributeWithDetails]
