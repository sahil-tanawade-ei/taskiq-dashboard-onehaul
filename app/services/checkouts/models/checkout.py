import datetime
import uuid

from sqlalchemy import UUID, ForeignKey, Integer, Sequence, String, desc, DateTime
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutSourceType, CheckoutState, CheckoutType
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.checkouts.models.sea_fcl_freight_checkout import SeaFclFreightCheckout


class Checkout(PrimaryDbBaseModel):
    __tablename__ = "checkouts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    serial_id_seq = Sequence("checkout_serial_id_seq", start=10000)
    serial_id: Mapped[int] = mapped_column(
        serial_id_seq, server_default=serial_id_seq.next_value(), nullable=False, index=True, unique=True
    )

    organization_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("organizations.id"), nullable=False, index=True
    )
    organization_persona_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("organization_personas.id"), nullable=False, index=True
    )
    organization_user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("organization_users.id"), nullable=False, index=True
    )
    tenant_entity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenant_entities.id"), nullable=False, index=True
    )

    source_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    checkout_type: Mapped[str] = mapped_column(String, nullable=False, index=True)

    origin_location_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenant_locations.id"), nullable=False, index=True
    )
    destination_location_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenant_locations.id"), nullable=False, index=True
    )

    commodity_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("tenant_commodities.id"), nullable=False, index=True
    )

    primary_service: Mapped[str] = mapped_column(String, nullable=False, index=True)
    additional_services: Mapped[list[str] | None] = mapped_column(
        ARRAY(String), nullable=True
    )

    transit_time_days: Mapped[int] = mapped_column(Integer, nullable=False)
    expire_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    currency: Mapped[str] = mapped_column(String, nullable=False, index=True)
    is_shared: Mapped[bool] = mapped_column(nullable=False, default=False)
    reference_id: Mapped[UUID] = mapped_column(UUID, nullable=False, index=True, unique=True, default=uuid.uuid4)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ============================= Relationships ============================= #

    organization = relationship("Organization")
    organization_user = relationship("OrganizationUser")
    origin_location = relationship(
        "TenantLocation", foreign_keys=[origin_location_id]
    )
    destination_location = relationship(
        "TenantLocation", foreign_keys=[destination_location_id]
    )
    commodity = relationship("TenantCommodity")
    charges = relationship("CheckoutServiceCharge", back_populates="checkout")
    routes = relationship("CheckoutRoute", back_populates="checkout")
    sea_fcl_freight_commodities = relationship(
        "CheckoutSeaFclFreightServiceCommodity", back_populates="checkout"
    )
    sea_fcl_freight_checkouts = relationship(
        "SeaFclFreightCheckout",
        back_populates="checkout",
        order_by=lambda: desc(SeaFclFreightCheckout.created_at),
        primaryjoin="and_(Checkout.id == SeaFclFreightCheckout.checkout_id)"
    )

    latest_sea_fcl_freight_checkout: Mapped[SeaFclFreightCheckout] = relationship(
        "SeaFclFreightCheckout",
        uselist=False,
        primaryjoin="and_(Checkout.id == SeaFclFreightCheckout.checkout_id)",
        order_by=lambda: desc(SeaFclFreightCheckout.created_at),
    )

    # =============================== Validations =============================== #

    @validates("checkout_type")
    def validate_checkout_type(self, _, value):
        if value not in CheckoutType._value2member_map_:
            raise AppValidationError(details={"checkout_type": "Invalid checkout type"})
        return value

    @validates("primary_service")
    def validate_primary_service(self, _, value):
        if value not in ServiceType._value2member_map_:
            raise AppValidationError(details={"primary_service": "Invalid service type"})
        return value

    # @validates("expire_at")
    # def validate_expire_at(self, key, value):
    #     if value:
    #         if isinstance(value, datetime.date) and not isinstance(value, datetime.datetime):
    #             value = datetime.datetime.combine(value, datetime.time.max, tzinfo=datetime.timezone.utc)
    #         now = datetime.datetime.now(datetime.timezone.utc)
    #         if value <= now:
    #             raise AppValidationError(details={"expire_at": "Expiration date must be in the future"})
    #     return value

    @validates("state")
    def validate_state(self, _, value):
        valid_states = [state.value for state in CheckoutState]
        if value not in valid_states:
            raise AppValidationError(details={"state": "Invalid checkout state"})
        return value

    @validates("source_type")
    def validate_source_type(self, _, value):
        valid_source_types = [s.value for s in CheckoutSourceType]
        if value not in valid_source_types:
            raise AppValidationError(details={"source_type": "Invalid checkout source type"})
        return value

    def is_expired(self) -> bool:
        if self.state == CheckoutState.EXPIRED.value:
            return True

        if self.expire_at:
            now = datetime.datetime.now(datetime.timezone.utc)

            if isinstance(self.expire_at, datetime.date) and not isinstance(self.expire_at, datetime.datetime):
                return now.date() >= self.expire_at

            return now >= self.expire_at
        return False
