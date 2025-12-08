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
    margin_value: Mapped[float | None] = mapped_column(Float, nullable=False)
    margin_min_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    margin_max_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    tenant_currency: Mapped[str] = mapped_column(String, nullable=False)
    tenant_currency_id: Mapped[int] = mapped_column(ForeignKey("tenant_currencies.id"), nullable=False)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # Relationships
    margin_attribute: Mapped["MarginAttribute"] = relationship("MarginAttribute", back_populates="margin_slabs")
    tenant_currency_obj: Mapped["TenantCurrency"] = relationship("TenantCurrency", foreign_keys=[tenant_currency_id])

    def __repr__(self) -> str:
        return (
            f"<MarginSlab(id={self.id}, margin_attribute_id={self.margin_attribute_id}, "
            f"slab_type='{self.slab_type}', margin_type='{self.margin_type}', "
            f"slab_lower_limit={self.slab_lower_limit}, slab_upper_limit={self.slab_upper_limit})>",
            f"margin_value='{self.margin_value}', margin_min_value='{self.margin_min_value}', margin_max_value='{self.margin_max_value}'",
            f"tenant_currency='{self.tenant_currency}', tenant_currency_id={self.tenant_currency_id}, state='{self.state}')>"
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
    def validate_slab_limits(self, key, value: int | None) -> int | None:
        """
        Validate slab limits based on slab_type:
        - If slab_type is 'slab' (tiered): both lower_limit and upper_limit must be present
        - If slab_type is 'flat': both lower_limit and upper_limit must be None
        - When both are present, lower_limit must be less than upper_limit
        """
        # Get the current slab_type value (might be set before limits)
        slab_type = getattr(self, "slab_type", None)
        
        # If slab_type is not set yet, we can't validate - skip validation
        if slab_type is None:
            return value
        
        # Check if this is lower_limit or upper_limit
        is_lower = key == "slab_lower_limit"
        is_upper = key == "slab_upper_limit"
        
        # Get the other limit value
        if is_lower:
            other_limit = getattr(self, "slab_upper_limit", None)
        else:
            other_limit = getattr(self, "slab_lower_limit", None)

        # Validate based on slab_type
        if slab_type == MarginSlabType.TIERED.value:  # tiered/slab type
            if value is None:
                raise AppValidationError(
                    f"For slab_type '{slab_type}', both slab_lower_limit and slab_upper_limit must be present. "
                    f"{key} cannot be None."
                )
            # If both limits are now set, validate lower < upper
            if is_lower and other_limit is not None:
                if value >= other_limit:
                    raise AppValidationError(
                        f"slab_lower_limit ({value}) must be less than slab_upper_limit ({other_limit})"
                    )
            elif is_upper and other_limit is not None:
                if other_limit >= value:
                    raise AppValidationError(
                        f"slab_lower_limit ({other_limit}) must be less than slab_upper_limit ({value})"
                    )
        elif slab_type == MarginSlabType.FLAT.value:  # flat type
            if value is not None:
                raise AppValidationError(
                    f"For slab_type '{slab_type}', both slab_lower_limit and slab_upper_limit must be None. "
                    f"{key} cannot have a value."
                )
        
        return value

    def _validate_slab_limits_complete(self) -> None:
        """
        Complete validation of slab limits after all fields are set.
        This ensures the final state is valid regardless of the order fields were set.
        """
        slab_type = self.slab_type
        lower_limit = self.slab_lower_limit
        upper_limit = self.slab_upper_limit

        if slab_type == MarginSlabType.TIERED.value:  # tiered/slab type
            if lower_limit is None or upper_limit is None:
                raise AppValidationError(
                    f"For slab_type '{slab_type}', both slab_lower_limit and slab_upper_limit must be present. "
                    f"Current values: slab_lower_limit={lower_limit}, slab_upper_limit={upper_limit}"
                )
            if lower_limit >= upper_limit:
                raise AppValidationError(
                    f"slab_lower_limit ({lower_limit}) must be less than slab_upper_limit ({upper_limit})"
                )
        elif slab_type == MarginSlabType.FLAT.value:  # flat type
            if lower_limit is not None or upper_limit is not None:
                raise AppValidationError(
                    f"For slab_type '{slab_type}', both slab_lower_limit and slab_upper_limit must be None. "
                    f"Current values: slab_lower_limit={lower_limit}, slab_upper_limit={upper_limit}"
                )


@event.listens_for(MarginSlab, "before_insert")
@event.listens_for(MarginSlab, "before_update")
def validate_margin_slab_limits(mapper, connection, target):
    """Validate slab limits before insert or update."""
    target._validate_slab_limits_complete()
