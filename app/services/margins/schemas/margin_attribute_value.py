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
from app.services.margins.models import margin_attribute


class BaseMarginAttributeValue(BaseSchema):
    value_structure: ValueStructure
    tier_basis: TierBasis | None = None
    value_expression: ValueExpression
    percentage_base: PercentageBase | None = None
    applicable_services: ApplicableServices
    distribution_method: DistributionMethod | None = None
    state: MarginAttributeValueState = MarginAttributeValueState.ACTIVE


class MarginAttributeValueCreate(BaseMarginAttributeValue):
    margin_attribute_id: int


class MarginAttributeValueUpdate(BaseSchema):
    id: int
    margin_attribute_id: int | None = None
    value_structure: ValueStructure | None = None
    tier_basis: TierBasis | None = None
    value_expression: ValueExpression | None = None
    percentage_base: PercentageBase | None = None
    applicable_services: ApplicableServices | None = None
    distribution_method: DistributionMethod | None = None
    state: MarginAttributeValueState | None = None


class MarginAttributeValueRead(BaseMarginAttributeValue):
    id: int
    state: MarginAttributeValueState

