import uuid

from sqlalchemy import ForeignKey, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.rms_enums import (
    SeaFclFreightRateServiceApplicableAt,
    SeaFclFreightRateServicePaymentTerm,
    SeaFclFreightRateServiceState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRateService(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rate_services"

    id: Mapped[int] = mapped_column(primary_key=True)
    sea_fcl_freight_rate_id: Mapped[int] = mapped_column(
        ForeignKey("sea_fcl_freight_rates.id"), nullable=False, index=True
    )
    sea_fcl_freight_rate_version_id: Mapped[int] = mapped_column(
        ForeignKey("sea_fcl_freight_rate_versions.id"), nullable=False, index=True
    )
    service_type: Mapped[str] = mapped_column(nullable=False)
    applicability: Mapped[str] = mapped_column(nullable=False)
    payment_term: Mapped[str] = mapped_column(nullable=True)
    rate_source_type: Mapped[str] = mapped_column(nullable=True)
    rate_source_id: Mapped[int] = mapped_column(nullable=True)
    transportation_leg: Mapped[int] = mapped_column(nullable=True)
    transportation_mode: Mapped[str] = mapped_column(nullable=True)
    state: Mapped[str] = mapped_column(nullable=False, index=True)
    reference_id: Mapped[uuid.UUID] = mapped_column(Uuid, default=uuid.uuid4, nullable=False, index=True)

    # =================== Constraints =====================
    __table_args__ = (
        UniqueConstraint(
            "sea_fcl_freight_rate_id", "sea_fcl_freight_rate_version_id",
            "service_type", "applicability", "transportation_leg", name="uq_sea_fcl_freight_rate_service"
        ),
    )

    # =================== Relationships =====================
    sea_fcl_freight_rate: Mapped["SeaFclFreightRate"] = relationship(foreign_keys=[sea_fcl_freight_rate_id])
    sea_fcl_freight_rate_version: Mapped["SeaFclFreightRateVersion"] = relationship(
        foreign_keys=[sea_fcl_freight_rate_version_id]
    )
    sea_fcl_freight_rate_charges: Mapped[list["SeaFclFreightRateCharge"]] = relationship(
        back_populates="sea_fcl_freight_rate_service",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            f"<SeaFclFreightRateService(id={self.id}, service_type={self.service_type}, "
            f"applicability={self.applicability}, payment_term={self.payment_term}, "
            f"rate_source_type={self.rate_source_type}, state={self.state})>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in SeaFclFreightRateServiceState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("service_type")
    def validate_service_type(self, key, value: str) -> str:
        if value not in ServiceType._value2member_map_:
            raise AppValidationError(f"Service type {value} is not valid")
        return value

    @validates("payment_term")
    def validate_payment_term(self, key, value: str) -> str:
        if value and value not in SeaFclFreightRateServicePaymentTerm._value2member_map_:
            raise AppValidationError(f"Payment term {value} is not valid")
        return value

    @validates("applicability")
    def validate_applicability(self, key, value: str) -> str:
        if value not in SeaFclFreightRateServiceApplicableAt._value2member_map_:
            raise AppValidationError(f"Applicable at {value} is not valid")
        return value
