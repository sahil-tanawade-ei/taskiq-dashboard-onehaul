from sqlalchemy import ForeignKey, Sequence, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateMovementType,
    SeaFclFreightRateState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRate(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rates"

    id: Mapped[int] = mapped_column(primary_key=True)

    serial_id_seq = Sequence("sea_fcl_freight_rates_serial_id_seq", start=10000)
    serial_id: Mapped[int] = mapped_column(
        serial_id_seq, server_default=serial_id_seq.next_value(), nullable=False, index=True, unique=True
    )
    rate_detail_id: Mapped[int] = mapped_column(ForeignKey("rate_details.id"), nullable=False, index=True)
    movement_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    movement_via_location_id: Mapped[int | None] = mapped_column(
        ForeignKey("tenant_locations.id"), nullable=True, index=True
    )

    # ========== origin locations ==========
    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    origin_transportation_mode1: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    origin_leg1_location_id: Mapped[int | None] = mapped_column(
        ForeignKey("tenant_locations.id"), nullable=True, index=True
    )
    origin_transportation_mode2: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    origin_main_port_id: Mapped[int | None] = mapped_column(
        ForeignKey("tenant_locations.id"), nullable=False, index=True
    )


   # ========== Remove columns =================
    pol_transportation_mode_leg1: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    pol_location_id1: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    pol_transportation_mode_leg2: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    pol_location_id2: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    # ============================================

    # ========== destination locations ==========
    destination_main_port_id: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    destination_transportation_mode1: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    destination_leg1_location_id: Mapped[int | None] = mapped_column(
        ForeignKey("tenant_locations.id"), nullable=True, index=True
    )
    destination_transportation_mode2: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)

    # ========== remove columns ==========
    pod_location_id1: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    pod_transportation_mode_leg1: Mapped[str] = mapped_column(String, nullable=True, index=True)
    pod_location_id2: Mapped[int | None] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    pod_transportation_mode_leg2: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    # ==================================================

    # ========== other fields ==========
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=False, index=True)
    commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=False, index=True)
    container_id: Mapped[int] = mapped_column(ForeignKey("tenant_containers.id"), nullable=False, index=True)
    trade_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    current_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("sea_fcl_freight_rate_versions.id"),
        nullable=True, index=True
    )
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ========== Relationships ==========
    rate_detail: Mapped["RateDetail"] = relationship()
    origin_location: Mapped["TenantLocation"] = relationship(foreign_keys=[origin_location_id])
    pol_location1: Mapped["TenantLocation"] = relationship(foreign_keys=[pol_location_id1])
    pol_location2: Mapped["TenantLocation"] = relationship(foreign_keys=[pol_location_id2])
    pod_location1: Mapped["TenantLocation"] = relationship(foreign_keys=[pod_location_id1])
    pod_location2: Mapped["TenantLocation"] = relationship(foreign_keys=[pod_location_id2])
    destination_location: Mapped["TenantLocation"] = relationship(foreign_keys=[destination_location_id])
    movement_via_location: Mapped["TenantLocation"] = relationship(foreign_keys=[movement_via_location_id])
    operator: Mapped["TenantOperator"] = relationship(foreign_keys=[operator_id])
    commodity: Mapped["TenantCommodity"] = relationship(foreign_keys=[commodity_id])
    container: Mapped["TenantContainer"] = relationship(foreign_keys=[container_id])
    charges: Mapped[list["SeaFclFreightRateCharge"]] = relationship(back_populates="sea_fcl_freight_rate")
    current_rate_version: Mapped["SeaFclFreightRateVersion"] = relationship(
        "SeaFclFreightRateVersion",
        primaryjoin="SeaFclFreightRate.current_version_id == SeaFclFreightRateVersion.id"
    )
    current_rate_services: Mapped[list["SeaFclFreightRateService"]] = relationship(
        "SeaFclFreightRateService",
        primaryjoin=(
            "SeaFclFreightRate.id == foreign(SeaFclFreightRateService.sea_fcl_freight_rate_id)"
            "and SeaFclFreightRate.current_version_id == foreign(SeaFclFreightRateService.rate_version_id)"
        )
    )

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

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in SeaFclFreightRateState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value
