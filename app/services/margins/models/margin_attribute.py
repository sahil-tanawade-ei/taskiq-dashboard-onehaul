from sqlalchemy import ARRAY, Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.margin_enums import MarginAttributeState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

class MarginAttribute(PrimaryDbBaseModel):
    __tablename__ = "margin_attributes"

    id: Mapped[int] = mapped_column(primary_key=True)
    margin_id: Mapped[int] = mapped_column(ForeignKey("margins.id"), nullable=False, index=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # Relationships
    margin: Mapped["Margin"] = relationship("Margin", back_populates="margin_attributes")

    # One-to-one relationship with margin attribute value
    margin_attribute_value: Mapped["MarginAttributeValue | None"] = relationship(
        "MarginAttributeValue", back_populates="margin_attribute", uselist=False
    )

    # One-to-many relationship with margin slabs
    margin_slabs: Mapped[list["MarginSlab"]] = relationship(
        "MarginSlab", back_populates="margin_attribute"
    )

    def __repr__(self) -> str:
        return (
            f"<MarginAttribute(id={self.id}, margin_id={self.margin_id}, "
            f"state='{self.state}')>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in MarginAttributeState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

