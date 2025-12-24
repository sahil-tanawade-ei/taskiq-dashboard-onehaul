from app.constants.enums.margin_enums import MarginAttributeState
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginRead, MarginReadSummary
from app.services.margins.schemas.margin_attribute import MarginAttributeRead
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabRead


class GetMarginRequest(BaseSchema):
    id: int


class MarginAttributeWithDetails(BaseSchema):
    id: int
    state: MarginAttributeState
    margin_attribute_value: MarginAttributeValueRead | None = None
    margin_slabs: list[MarginSlabRead]


class GetMarginResponse(MarginReadSummary):
    margin_attributes: list[MarginAttributeWithDetails]

