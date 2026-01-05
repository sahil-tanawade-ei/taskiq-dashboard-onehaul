from pydantic import Field

from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.get_margin import MarginAttributeWithDetails
from app.services.margins.schemas.margin_attribute import CreateMarginAttributeRequest


class CreateMarginAttributesAndSlabsRequest(BaseSchema):
    margin_attributes: list[CreateMarginAttributeRequest] = Field(min_length=1)


class CreateMarginAttributesAndSlabsResponse(BaseSchema):
    margin_attributes: list[MarginAttributeWithDetails]

