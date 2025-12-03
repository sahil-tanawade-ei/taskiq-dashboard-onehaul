from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin_attribute import MarginAttributeCreate, MarginAttributeRead


class CreateMarginAttributesAndSlabsRequest(BaseSchema):
    margin_attributes: list[MarginAttributeCreate] 


class CreateMarginAttributesAndSlabsResponse(BaseSchema):
    margin_attributes: list[MarginAttributeRead]

