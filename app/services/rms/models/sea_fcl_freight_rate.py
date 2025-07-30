from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy import String, Integer, Float, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB

from utility_app.constants.enums.global_enums import TradeType
from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateValidityBasis,
    SeaFclFreightRatePaymentTerm,
    SeaFclFreightRateState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRate(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rates"

    id: Mapped[int] = mapped_column(primary_key=True)
    serial_id: Mapped[int] = mapped_column(nullable=False, index=True)
    rate_detail_id: Mapped[int] = mapped_column(ForeignKey("rate_details.id"), nullable=False, index=True)
    movement_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    movement_via_location_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True,
                                                                 index=True)

    # ========== origin locations ==========
    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    origin_transportation_mode_leg1: Mapped[str] = mapped_column(String, nullable=False, index=True)
    pol_location_id1: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    origin_transportation_mode_leg2: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    pol_location_id2: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)

    # ========== destination locations ==========
    pod_location_id1: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    pod_transportation_mode_leg2: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    pod_location_id2: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    pod_transportation_mode_leg1: Mapped[str] = mapped_column(String, nullable=False, index=True)
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)

    # ========== other fields ==========
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=False, index=True)
    commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=False, index=True)
    container_id: Mapped[int] = mapped_column(ForeignKey("tenant_containers.id"), nullable=False, index=True)
    trade_type: Mapped[str] = mapped_column(String, nullable=False, index=True)

    version_number: Mapped[float] = mapped_column(nullable=False)
    validity_start_date: Mapped[int] = mapped_column(nullable=False)
    validity_end_date: Mapped[int] = mapped_column(nullable=False)
    validity_basis: Mapped[str] = mapped_column(String, nullable=False)
    payment_term: Mapped[str] = mapped_column(String, nullable=False, index=True)

    origin_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    destination_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ========== Relationships ==========
    origin_location: Mapped["TenantLocation"] = relationship(foreign_keys=[origin_location_id])
    pol_location1: Mapped["TenantLocation"] = relationship(foreign_keys=[pol_location_id1])
    pol_location2: Mapped["TenantLocation"] = relationship(foreign_keys=[pol_location_id2])
    pod_location1: Mapped["TenantLocation"] = relationship(foreign_keys=[pod_location_id1])
    pod_location2: Mapped["TenantLocation"] = relationship(foreign_keys=[pod_location_id2])
    destination_location: Mapped["TenantLocation"] = relationship(foreign_keys=[destination_location_id])
    operator: Mapped["TenantOperator"] = relationship(foreign_keys=[operator_id])
    commodity: Mapped["TenantCommodity"] = relationship(foreign_keys=[commodity_id])
    container: Mapped["TenantContainer"] = relationship(foreign_keys=[container_id])
    charges: Mapped[list["SeaFclFreightRateCharge"]] = relationship(back_populates="sea_fcl_freight_rate")

    def __repr__(self):
        return (
            f"<SeaFclFreightRate(id={self.id}, serial_id={self.serial_id}, "
            f"rate_detail_id={self.rate_detail_id}, movement_type={self.movement_type}, "
            f"origin_location_id={self.origin_location_id}, destination_location_id={self.destination_location_id}, "
            f"commodity_id={self.commodity_id}, container_id={self.container_id}, "
            f"trade_type={self.trade_type}, state={self.state})>"
        )

    @validates("movement_type")
    def validate_movement_type(self, key, value: str) -> str:
        if value not in SeaFclFreightRateMovementType._value2member_map_:
            raise AppValidationError(f"Movement type {value} is not valid")
        return value

    @validates("trade_type")
    def validate_trade_type(self, key, value: str) -> str:
        if value not in TradeType._value2member_map_:
            raise AppValidationError(f"Trade type {value} is not valid")
        return value

    @validates("validity_basis")
    def validate_validity_basis(self, key, value: str) -> str:
        if value not in SeaFclFreightRateValidityBasis._value2member_map_:
            raise AppValidationError(f"Validity basis {value} is not valid")
        return value

    @validates("payment_term")
    def validate_payment_term(self, key, value: str) -> str:
        if value not in SeaFclFreightRatePaymentTerm._value2member_map_:
            raise AppValidationError(f"Payment term {value} is not valid")
        return value

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in SeaFclFreightRateState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("origin_location_id", "destination_location_id")
    def validate_location_id(self, key, value: int) -> int:
        if self.origin_location_id == self.destination_location_id:
            raise AppValidationError("Origin and destination locations cannot be the same.")
        return value

    @validates("pol_location_id1", "pol_location_id2", "pod_location_id1", "pod_location_id2")
    def validate_port_location_id(self, key, value: int | None) -> int | None:
        if value is not None:
            if value == self.origin_location_id:
                raise AppValidationError(f"{key} cannot be the same as origin location.")
            if value == self.destination_location_id:
                raise AppValidationError(f"{key} cannot be the same as destination location.")
        return value
