from app.constants.enums.margin_enums import MarginAttributeState
from app.extensions.base_schema import BaseSchema
from app.services.margins.schemas.margin_attribute_value import BaseMarginAttributeValue, MarginAttributeValueRead
from app.services.margins.schemas.margin_slab import BaseMarginSlab, MarginSlabRead


class BaseMarginAttribute(BaseSchema):
    margin_id: int
    state: MarginAttributeState = MarginAttributeState.ACTIVE


class MarginAttributeValueWithSlabs(BaseMarginAttributeValue):
    margin_slabs: list[BaseMarginSlab]


class MarginAttributeCreate(BaseMarginAttribute):
    margin_attribute_value: MarginAttributeValueWithSlabs | None = None


class MarginAttributeUpdate(BaseSchema):
    id: int
    margin_id: int | None = None


class MarginAttributeRead(BaseMarginAttribute):
    id: int
    margin_attribute_value: MarginAttributeValueRead | None = None
