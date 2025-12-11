from app.constants.enums.margin_enums import MarginAttributeState
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin_attribute_value import CreateMarginAttributeValueRequest
from app.services.margins.schemas.margin_attribute_value import UpdateMarginAttributeValueRequest
from pydantic import Field

class BaseMarginAttribute(BaseSchema):
    margin_id: int
    state: MarginAttributeState = MarginAttributeState.ACTIVE


class CreateMarginAttributeRequest(BaseMarginAttribute):
    margin_attribute_value: CreateMarginAttributeValueRequest


class UpdateMarginAttributeRequest(BaseMarginAttribute):
    margin_attribute_value: UpdateMarginAttributeValueRequest


class MarginAttributeCreate(BaseMarginAttribute):
    pass


class MarginAttributeRead(BaseMarginAttribute):
    id: int
    state: MarginAttributeState
