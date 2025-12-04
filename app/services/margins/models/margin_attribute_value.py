from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.margin_enums import (
    MarginAttributeValueState,
    ValueStructure,
    ValueExpression,
    TierBasis,
    PercentageBase,
    ApplicableServices,
    DistributionMethod
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

class MarginAttributeValue(PrimaryDbBaseModel):
    __tablename__ = "margin_attribute_values"

    id: Mapped[int] = mapped_column(primary_key=True)
    margin_attribute_id: Mapped[int] = mapped_column(ForeignKey("margin_attributes.id"), nullable=False, index=True)
    value_structure: Mapped[str] = mapped_column(String, nullable=False)
    tier_basis: Mapped[str | None] = mapped_column(String, nullable=True)
    value_expression: Mapped[str] = mapped_column(String, nullable=False)
    percentage_base: Mapped[str | None] = mapped_column(String, nullable=True)
    applicable_services: Mapped[str] = mapped_column(String, nullable=False)
    distribution_method: Mapped[str] = mapped_column(String, nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # Relationships
    margin_attribute: Mapped["MarginAttribute"] = relationship("MarginAttribute", back_populates="margin_attribute_value")

    def __repr__(self) -> str:
        return (
            f"<MarginAttributeValue(id={self.id}, margin_attribute_id={self.margin_attribute_id}, "
            f"value_structure='{self.value_structure}', value_expression='{self.value_expression}', "
            f"percentage_base='{self.percentage_base}', distribution_method='{self.distribution_method}'",
            f"applicable_services='{self.applicable_services}', state='{self.state}')>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in MarginAttributeValueState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("value_structure")
    def validate_value_structure(self, key, value: str) -> str:
        if value not in ValueStructure._value2member_map_:
            raise AppValidationError(f"Value structure {value} is not valid")        
        return value

    @validates("tier_basis")
    def validate_tier_basis(self, key, value: str | None) -> str | None:
        # If value_structure is tiered, tier_basis must be provided
        if self.value_structure == ValueStructure.TIERED.value:
            if value is None:
                raise AppValidationError("Tier basis is required when value structure is tiered")
            if value not in TierBasis._value2member_map_:
                raise AppValidationError(f"Tier basis {value} is not valid")
        else:
            # If value_structure is not tiered, tier_basis must be None
            if value is not None:
                raise AppValidationError("Tier basis should be null when value structure is not tiered")

        return value

    @validates("value_expression")
    def validate_value_expression(self, key, value: str) -> str:
        if value not in ValueExpression._value2member_map_:
            raise AppValidationError(f"Value expression {value} is not valid")
        return value

    @validates("percentage_base")
    def validate_percentage_base(self, key, value: str | None) -> str | None:
        # If value_expression is percentage, percentage_base must be provided
        if self.value_expression == ValueExpression.PERCENTAGE.value:
            if value is None:
                raise AppValidationError("Percentage base is required when value expression is percentage")
            if value not in PercentageBase._value2member_map_:
                raise AppValidationError(f"Percentage base {value} is not valid")
        else:
            # If value_expression is not percentage, percentage_base must be None
            if value is not None:
                raise AppValidationError("Percentage base should be null when value expression is not percentage")
        
        return value

    @validates("applicable_services")
    def validate_applicable_services(self, key, value: str) -> str:
        if value not in ApplicableServices._value2member_map_:
            raise AppValidationError(f"Applicable services {value} is not valid")
        return value

    @validates("distribution_method")
    def validate_distribution_method(self, key, value: str) -> str:
        if value not in DistributionMethod._value2member_map_:
            raise AppValidationError(f"Distribution method {value} is not valid")
        return value
