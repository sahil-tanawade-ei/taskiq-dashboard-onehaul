from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin import MarginRead
from app.services.margins.schemas.margin_attribute import MarginAttributeRead
from app.services.margins.schemas.margin_attribute_value import MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import MarginSlabRead


class GetMarginRequest(BaseSchema):
    id: int


class MarginAttributeWithDetails(MarginAttributeRead):
    margin_slabs: list[MarginSlabRead]


class GetMarginResponse(BaseSchema):
    margin: MarginRead
    margin_attributes: list[MarginAttributeWithDetails]

