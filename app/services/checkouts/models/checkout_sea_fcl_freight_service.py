from sqlalchemy import ForeignKey, String, Float, Integer, Boolean, Sequence, and_, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates, foreign
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState, CheckoutServiceChargeState, \
    CheckoutPortAndTerminalServiceState, CheckoutDocumentAndAdminServiceState, CheckoutHaulageFclFreightServiceState
from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.checkouts.models.checkout_document_and_admin_service import CheckoutDocumentAndAdminService
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightService
from app.services.checkouts.models.checkout_port_and_terminal_service import CheckoutPortAndTerminalService
from app.services.checkouts.models.checkout_service_charge import CheckoutServiceCharge


class CheckoutSeaFclFreightService(PrimaryDbBaseModel):
    __tablename__ = "checkout_sea_fcl_freight_services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    checkout_id: Mapped[int] = mapped_column(ForeignKey("checkouts.id"), nullable=False, index=True)
    container_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    container_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    container_size: Mapped[str] = mapped_column(String, nullable=False)
    commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=False, index=True)
    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    movement_type: Mapped[str] = mapped_column(String, nullable=True)
    movement_via_location_ids: Mapped[list[int] | None] = mapped_column(ARRAY(Integer), nullable=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=False, index=True)
    service_provider_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    origin_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    destination_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    cargo_weight: Mapped[float | None] = mapped_column(Float, nullable=False, default=0.0)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (
            f"<CheckoutSeaFclFreightService(id={self.id}, checkout_id={self.checkout_id}, "
            f"origin_location_id={self.origin_location_id}, destination_location_id={self.destination_location_id}, "
            f"operator_id={self.operator_id}, container_count={self.container_count}, is_primary={self.is_primary}, "
            f"state='{self.state}')>"
        )

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout", lazy="selectin")
    origin_location = relationship("TenantLocation", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("TenantLocation", foreign_keys=[destination_location_id], lazy="selectin")
    operator = relationship("TenantOperator", lazy="selectin")
    commodity = relationship("TenantCommodity", lazy="selectin")
    service_provider = relationship("Organization", lazy="selectin")
    container_commodity_mappings = relationship("CheckoutSeaFclFreightServiceCommodity", lazy="selectin")

    charges = relationship(
        "CheckoutServiceCharge",
        primaryjoin=lambda: and_(
            foreign(CheckoutServiceCharge.service_id) == CheckoutSeaFclFreightService.id,
            CheckoutServiceCharge.service_type == ServiceType.SEA_FCL_FREIGHT.value,
            CheckoutServiceCharge.state == CheckoutServiceChargeState.ACTIVE.value,
        ), lazy="selectin", uselist=True
    )

    port_and_terminal_services = relationship(
        "CheckoutPortAndTerminalService",
        primaryjoin=lambda: and_(
            foreign(CheckoutPortAndTerminalService.primary_service_id)
            == CheckoutSeaFclFreightService.id,
            CheckoutPortAndTerminalService.primary_service_type
            == ServiceType.SEA_FCL_FREIGHT.value,
            CheckoutPortAndTerminalService.state == CheckoutPortAndTerminalServiceState.ACTIVE.value,
        ),
        viewonly=True,
        uselist=True,
    )

    document_and_admin_services = relationship(
        "CheckoutDocumentAndAdminService",
        primaryjoin=lambda: and_(
            foreign(CheckoutDocumentAndAdminService.primary_service_id)
            == CheckoutSeaFclFreightService.id, CheckoutDocumentAndAdminService.primary_service_type ==
            ServiceType.SEA_FCL_FREIGHT.value,
            CheckoutDocumentAndAdminService.state == CheckoutDocumentAndAdminServiceState.ACTIVE.value,
        ),
        viewonly=True,
        uselist=True,
    )

    haulage_fcl_freight_services = relationship(
        "CheckoutHaulageFclFreightService",
        primaryjoin=lambda: and_(
            foreign(CheckoutHaulageFclFreightService.primary_service_id)
            == CheckoutSeaFclFreightService.id,
            CheckoutHaulageFclFreightService.primary_service_type == ServiceType.SEA_FCL_FREIGHT.value,
            CheckoutHaulageFclFreightService.state == CheckoutHaulageFclFreightServiceState.ACTIVE.value,
        ),
        viewonly=True,
        uselist=True,
    )

    # =============================== Validations =============================== #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutSeaFclFreightState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value

    @validates("container_count")
    def validate_container_count(self, key: str, value: int) -> int:
        if value < 0:
            raise AppValidationError(details={"container_count": "Container count cannot be negative"})
        return value

    @validates("movement_type")
    def validate_movement_type(self, key: str, value: str) -> str:
        allowed_types = SeaFclFreightRateMovementType._value2member_map_

        if value not in allowed_types:
            raise AppValidationError(details={"movement_type": "Invalid movement type"})
        return value
