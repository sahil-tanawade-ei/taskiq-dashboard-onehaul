from sqlalchemy import Float, ForeignKey, Integer, String, event
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.margin_enums import (
    MarginSlabMarginType,
    MarginSlabState,
    MarginSlabType,
    MarginSlabUnit,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class MarginSlab(PrimaryDbBaseModel):
    __tablename__ = "margin_slabs"

    id: Mapped[int] = mapped_column(primary_key=True)
    margin_attribute_id: Mapped[int] = mapped_column(ForeignKey("margin_attributes.id"), nullable=False, index=True)
    slab_type: Mapped[str] = mapped_column(String, nullable=False)
    slab_unit: Mapped[str | None] = mapped_column(String, nullable=True)
    slab_lower_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    slab_upper_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    margin_type: Mapped[str] = mapped_column(String, nullable=False)
    margin_value: Mapped[float] = mapped_column(Float, nullable=False)
    margin_min_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    margin_max_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    margin_currency: Mapped[str] = mapped_column(String, nullable=False)
    margin_currency_id: Mapped[int] = mapped_column(ForeignKey("tenant_currencies.id"), nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    slab_level: Mapped[int] = mapped_column(Integer, nullable=False)
    slab_currency: Mapped[str | None] = mapped_column(String, nullable=True)
    slab_currency_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_currencies.id"), nullable=True)

    # Relationships
    margin_attribute: Mapped["MarginAttribute"] = relationship("MarginAttribute", back_populates="margin_slabs")
    margin_currency_obj: Mapped["TenantCurrency"] = relationship("TenantCurrency", foreign_keys=[margin_currency_id])
    slab_currency_obj: Mapped["TenantCurrency"] = relationship("TenantCurrency", foreign_keys=[slab_currency_id], optional=True)

    def __repr__(self) -> str:
        return (
            f"<MarginSlab(id={self.id}, margin_attribute_id={self.margin_attribute_id}, "
            f"slab_type='{self.slab_type}', margin_type='{self.margin_type}', "
            f"slab_lower_limit={self.slab_lower_limit}, slab_upper_limit={self.slab_upper_limit})>",
            f"margin_value='{self.margin_value}', margin_min_value='{self.margin_min_value}', margin_max_value='{self.margin_max_value}'",
            f"margin_currency='{self.margin_currency}', margin_currency_id={self.margin_currency_id}, state='{self.state}')>"
        )
    
    @validates("slab_type")
    def validate_slab_type(self, key, value: str) -> str:
        if value not in MarginSlabType._value2member_map_:
            raise AppValidationError(f"Slab type {value} is not valid")
        return value

    @validates("slab_unit")
    def validate_slab_unit(self, key, value: str | None) -> str | None:
        if value is not None and value not in MarginSlabUnit._value2member_map_:
            raise AppValidationError(f"Slab unit {value} is not valid")
        return value

    @validates("margin_type")
    def validate_margin_type(self, key, value: str) -> str:
        if value not in MarginSlabMarginType._value2member_map_:
            raise AppValidationError(f"Margin type {value} is not valid")
        return value

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in MarginSlabState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("slab_lower_limit", "slab_upper_limit")
    def validate_slab_limits_flat(self, key, value: int | None) -> int | None:
        """
        Validate slab limits based on slab_type:
        - If slab_type is 'flat': {key} must be None
        """

        if self.slab_type == MarginSlabType.FLAT.value and value is not None:
            raise AppValidationError(f"For slab_type '{self.slab_type}', {key} must be None.")
        return value

    @validates("margin_min_value")
    def validate_margin_min_value(self, key, value: float | None) -> float | None:
        if self.margin_type == MarginSlabMarginType.PERCENTAGE.value:
            if value is None or value <= 0:
                raise AppValidationError(f"Margin value min must be greater than 0 for margin type '{self.margin_type}'.")

        return value

    @validates("margin_max_value")
    def validate_margin_max_value(self, key, value: float | None) -> float | None:
        if self.margin_type == MarginSlabMarginType.PERCENTAGE.value:
            if value is None or value <= 0:
                raise AppValidationError(f"Margin value max must be greater than 0 for margin type '{self.margin_type}'.")

            if value <= self.margin_min_value:
                raise AppValidationError(f"Margin value max must be greater than margin value min for margin type '{self.margin_type}'.")
        return value

    @validates("slab_level")
    def validate_slab_level(self, key, value: int) -> int:
        if value <= 0:
            raise AppValidationError(f"Slab level {value} must be greater than 0.")
        return value

    def _validate_slab_limits_flat(self) -> None:
        """
        Validate slab limits for flat slab type.
        """
        if self.slab_type == MarginSlabType.FLAT.value:
            if self.slab_lower_limit is not None:
                raise AppValidationError(f"For slab_type '{self.slab_type}', slab_lower_limit must be None.")
            if self.slab_upper_limit is not None:
                raise AppValidationError(f"For slab_type '{self.slab_type}', slab_upper_limit must be None.")


@event.listens_for(MarginSlab, "before_insert")
@event.listens_for(MarginSlab, "before_update")
def validate_margin_slab_limits_flat(mapper, connection, target):
    """Validate slab limits before insert or update."""
    target._validate_slab_limits_flat()
