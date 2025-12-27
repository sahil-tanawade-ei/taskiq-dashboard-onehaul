from sqlalchemy import ForeignKey, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutRouteState, CheckoutRouteServiceScope
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class CheckoutRoute(PrimaryDbBaseModel):
    __tablename__ = 'checkout_routes'

    id: Mapped[int] = mapped_column(primary_key=True)
    checkout_id: Mapped[int] = mapped_column(ForeignKey("checkouts.id"), nullable=False, index=True)
    origin_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=False, index=True)
    destination_location_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True, index=True)
    service_scope: Mapped[str] = mapped_column(String, nullable=False, index=True)
    service_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    service_type: Mapped[str] = mapped_column(String, nullable=False, index=True)
    primary_service_id: Mapped[int] = mapped_column(Integer, nullable=True, index=True)
    primary_service_type: Mapped[str] = mapped_column(String, nullable=True, index=True)
    sequence: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # ============================= Representation ============================= #

    def __repr__(self) -> str:
        return (
            f"<CheckoutRoute(id={self.id}, checkout_id={self.checkout_id}, "
            f"origin_location_id={self.origin_location_id}, destination_location_id={self.destination_location_id}, "
            f"service_scope='{self.service_scope}', service_type='{self.service_type}', "
            f"service_id={self.service_id}, primary_service_type='{self.primary_service_type}', "
            f"primary_service_id={self.primary_service_id})>"
        )

    # ============================= Relationships ============================= #

    checkout = relationship("Checkout", lazy="selectin")
    origin_location = relationship("TenantLocation", foreign_keys=[origin_location_id], lazy="selectin")
    destination_location = relationship("TenantLocation", foreign_keys=[destination_location_id], lazy="selectin")

    # =============================== Validations =============================== #

    @validates("state")
    def validate_state(self, key: str, value: str) -> str:
        allowed_states = CheckoutRouteState._value2member_map_
        if value not in allowed_states:
            raise AppValidationError(details={"state": "Invalid state"})
        return value

    @validates("service_scope")
    def validate_service_scope(self, key: str, value: str) -> str:
        allowed_scopes = CheckoutRouteServiceScope._value2member_map_
        if value not in allowed_scopes:
            raise AppValidationError(details={"service_scope": "Invalid service scope"})
        return value

    @validates("service_type")
    def validate_service_id(self, key: str, value: str) -> str:
        allowed_service_types = ServiceType._value2member_map_
        if value not in allowed_service_types:
            raise AppValidationError(details={"service_type": "Invalid service type"})
        return value

    @validates("primary_service_type")
    def validate_primary_service_type(self, key: str, value: str) -> str:
        if value is not None:
            allowed_service_types = ServiceType._value2member_map_
            if value not in allowed_service_types:
                raise AppValidationError(details={"primary_service_type": "Invalid primary service type"})
        return value
