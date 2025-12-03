from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.get_margin import MarginAttributeWithDetails
from app.services.margins.schemas.margin_attribute import MarginAttributeCreate


class CreateMarginAttributesAndSlabsRequest(BaseSchema):
    margin_attributes: list[MarginAttributeCreate] 


class CreateMarginAttributesAndSlabsResponse(BaseSchema):
    margin_attributes: list[MarginAttributeWithDetails]

