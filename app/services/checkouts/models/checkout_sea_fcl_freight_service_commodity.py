from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightServiceCommodityState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class CheckoutSeaFclFreightServiceCommodity(PrimaryDbBaseModel):
    __tablename__ = "checkout_sea_fcl_freight_service_commodities"

    id: Mapped[int] = mapped_column(primary_key=True)
    checkout_id: Mapped[int] = mapped_column(ForeignKey("checkouts.id"), nullable=False, index=True)
    sea_fcl_freight_checkout_id: Mapped[int] = mapped_column(
        ForeignKey("sea_fcl_freight_checkouts.id"), nullable=False, index=True
    )
    checkout_sea_fcl_freight_service_id: Mapped[int] = mapped_column(
        ForeignKey("checkout_sea_fcl_freight_services.id"), nullable=False, index=True
    )
    commodity_id: Mapped[int] = mapped_column(
        ForeignKey("tenant_commodities.id"), nullable=False, index=True
    )
    container_count: Mapped[int] = mapped_column(default=0)
    state: Mapped[str] = mapped_column(index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (f"<CheckoutSeaFclFreightServiceCommodity(id={self.id}, checkout_id={self.checkout_id}, "
                f"commodity_id={self.commodity_id}, count={self.container_count})>")

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout", lazy="selectin")
    checkout_sea_fcl_freight_service = relationship("CheckoutSeaFclFreightService", lazy="selectin")
    commodity = relationship("TenantCommodity", lazy="selectin")
    sea_fcl_freight_checkout = relationship("SeaFclFreightCheckout", lazy="selectin")

    # ============================= Validations ============================= #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutSeaFclFreightServiceCommodityState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state value."})
        return value

    @validates("container_count")
    def validate_container_count(self, key: str, value: int) -> int:
        if value < 0:
            raise AppValidationError(details={"container_count": "Container count cannot be negative."})
        return value
