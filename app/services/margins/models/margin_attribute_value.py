from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.margin_enums import MarginAttributeValueState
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
