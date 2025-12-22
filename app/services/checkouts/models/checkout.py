import datetime

from sqlalchemy import (
    Integer,
    String,
    ForeignKey,
    DateTime,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutType, CheckoutSourceType
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class Checkout(PrimaryDbBaseModel):
    __tablename__ = "checkouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), nullable=False, index=True)
    organization_user_id: Mapped[int] = mapped_column(ForeignKey("organization_users.id"), nullable=False, index=True)
    tenant_entity_id: Mapped[int] = mapped_column(ForeignKey("tenant_entities.id"), nullable=False, index=True)

    source_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    checkout_type: Mapped[str] = mapped_column(String, nullable=False, index=True)

    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id", nullable=False, index=True))
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)

    commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=False, index=True)
    primary_service: Mapped[str] = mapped_column(String, nullable=False, index=True)

    additional_services: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    transit_time_days: Mapped[int] = mapped_column(Integer, nullable=False)

    expire_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    remarks: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (
            f"<Checkout(id={self.id}, source_id={self.source_id}, source_type='{self.source_type}', "
            f"checkout_type='{self.checkout_type}', origin_location_id={self.origin_location_id}, "
            f"destination_location_id={self.destination_location_id}, commodity_id={self.commodity_id}, "
            f"primary_service='{self.primary_service}', transit_time_days={self.transit_time_days}, "
            f"expire_at='{self.expire_at}, state='{self.state}')>"
        )

    # ============================= Relationships ============================= #

    organization = relationship("Organization", lazy="selectin")
    organization_user = relationship("OrganizationUser", lazy="selectin")
    origin_location = relationship("TenantLocation", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("TenantLocation", foreign_keys=[destination_location_id], lazy="selectin")
    commodity = relationship("TenantCommodity", lazy="selectin")

    # =============================== Validations =============================== #

    @validates("checkout_type")
    def validate_checkout_type(self, key, value):
        valid_types = CheckoutType._value2member_map_
        if value not in valid_types:
            raise AppValidationError(details={"checkout_type": "Invalid checkout type"})
        return value

    @validates("primary_service")
    def validate_primary_service(self, key, value):
        valid_services = ServiceType._value2member_map_
        if value not in valid_services:
            raise AppValidationError(details={"primary_service": "Invalid service type"})
        return value

    @validates("expire_at")
    def validate_expire_at(self, key, value):
        if value <= datetime.datetime.now(datetime.timezone.utc):
            raise AppValidationError(details={"expire_at": "Invalid expiration date"})
        return value

    @validates("state")
    def validate_state(self, key, value):
        valid_states = [state.value for state in CheckoutType]
        if value not in valid_states:
            raise AppValidationError(details={"state": "Invalid checkout state"})
        return value

    @validates("source_type")
    def validate_source_type(self, key, value):
        valid_source_types = [source_type.value for source_type in CheckoutSourceType]
        if value not in valid_source_types:
            raise AppValidationError(details={"source_type": "Invalid checkout source type"})
        return value
