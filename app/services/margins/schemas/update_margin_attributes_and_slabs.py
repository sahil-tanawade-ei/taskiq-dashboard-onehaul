from app.constants.enums.margin_enums import MarginAttributeState
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.get_margin import MarginAttributeWithDetails
from app.services.margins.schemas.margin_attribute import MarginAttributeValueWithSlabs


class UpdateMarginAttributesAndSlabsRequest(BaseSchema):
    margin_attribute_id: int
    state: MarginAttributeState | None = None
    margin_attribute_value: MarginAttributeValueWithSlabs | None = None


class UpdateMarginAttributesAndSlabsResponse(BaseSchema):
    margin_attribute: MarginAttributeWithDetails

