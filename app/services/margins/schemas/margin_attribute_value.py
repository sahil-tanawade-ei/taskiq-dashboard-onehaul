from app.extensions.base_schema import BaseSchema
from app.constants.enums.margin_enums import (
    ApplicableServices,
    DistributionMethod,
    MarginAttributeValueState,
    PercentageBase,
    TierBasis,
    ValueExpression,
    ValueStructure,
)
from app.services.margins.schemas.margin_slab import CreateMarginSlabRequest
from app.services.margins.schemas.margin_slab import UpdateMarginSlabRequest
from pydantic import Field


class BaseMarginAttributeValue(BaseSchema):
    value_structure: ValueStructure
    tier_basis: TierBasis | None = None
    value_expression: ValueExpression
    percentage_base: PercentageBase | None = None
    applicable_services: ApplicableServices
    distribution_method: DistributionMethod | None = None
    state: MarginAttributeValueState = MarginAttributeValueState.ACTIVE


class CreateMarginAttributeValueRequest(BaseMarginAttributeValue):
    slab_currency: str | None = None    
    slab_currency_id: int | None = None
    margin_slabs: list[CreateMarginSlabRequest] = Field(min_length=1)


class MarginAttributeValueCreate(BaseMarginAttributeValue):
    margin_attribute_id: int


class MarginAttributeValueUpdate(BaseSchema):
    id: int
    value_structure: ValueStructure | None = None
    tier_basis: TierBasis | None = None
    value_expression: ValueExpression | None = None
    percentage_base: PercentageBase | None = None
    applicable_services: ApplicableServices | None = None
    distribution_method: DistributionMethod | None = None
    state: MarginAttributeValueState | None = None


class UpdateMarginAttributeValueRequest(MarginAttributeValueUpdate):
    slab_currency: str | None = None
    slab_currency_id: int | None = None
    margin_slabs: list[UpdateMarginSlabRequest] = Field(min_length=1)


class CurrencyDetails(BaseSchema):
    id: int
    name: str
    alphabetic_code: str
    numeric_code: str
    symbol: str | None = None       
    fractional_unit: str | None = None
    entity_flag: str | None = None


class MarginAttributeValueRead(BaseMarginAttributeValue):
    id: int
    state: MarginAttributeValueState
    slab_currency_detail: CurrencyDetails | None = None

