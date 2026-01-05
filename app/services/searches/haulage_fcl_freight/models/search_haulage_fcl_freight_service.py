from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, and_
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.searches.models.search_service_charge import SearchServicesCharge

if TYPE_CHECKING:
    from app.services.locations.models.tenant_location import TenantLocation


class SearchHaulageFclFreightService(PrimaryDbBaseModel):
    __tablename__ = 'search_haulage_fcl_freight_services'

    # indexes

    __table_args__ = (
        Index('ix_search_h_fcl_freight_services_primary_service_type_state', 'primary_service_id',
              'primary_service_type', 'state'),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    origin_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    destination_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True,
                                                                index=True)

    primary_service_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    primary_service_type: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    operator_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_operators.id'), nullable=True, index=False)
    service_provider_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=False)
    transportation_leg: Mapped[int | None] = mapped_column(Integer, nullable=True)
    applicability: Mapped[str | None] = mapped_column(String, nullable=True)

    total_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_amount_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    is_primary_service: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    all_services_total_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    all_services_total_amount_currency: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str | None] = mapped_column(String, nullable=False, index=True)

    container_size: Mapped[str] = mapped_column(String, nullable=False)
    container_type: Mapped[str] = mapped_column(String, nullable=False)
    containers_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)


    # Relationships
    origin_location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[origin_location_id])
    destination_location: Mapped['TenantLocation'] = relationship('TenantLocation',
                                                                  foreign_keys=[destination_location_id])
    transportation_mode: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    trip_type: Mapped[str | None] = mapped_column(String, nullable=True, index=False)

    included_in_primary_service: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    container_size: Mapped[str] = mapped_column(String, nullable=False)

    validity_start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_basis: Mapped[str] = mapped_column(String, nullable=True)


    charges = relationship(
        "SearchServicesCharge",
        primaryjoin=lambda: and_(
            foreign(SearchServicesCharge.service_id)
            == SearchHaulageFclFreightService.id,
            SearchServicesCharge.service_type == ServiceType.HAULAGE_FREIGHT.value,
        ),
        viewonly=True,
        uselist=True,
    )


    def __repr__(self) -> str:
        return (
            "<SearchHaulageFclFreightService("
            f"id={self.id}, "
            f"origin_location_id={self.origin_location_id}, "
            f"destination_location_id={self.destination_location_id}, "
            f"primary_service={self.primary_service_type}:{self.primary_service_id}, "
            f"transportation_leg={self.transportation_leg}, "
            f"applicability={self.applicability}, "
            f"state={self.state}"
            ")>"
        )

    @validates('total_amount', 'all_services_total_amount')
    def validate_amounts(self, key: str, value):
        if value is None:
            return value
        try:
            val = float(value)
        except Exception:
            raise AppValidationError(f"{key} must be a number")
        if val < 0:
            raise AppValidationError(f"{key} must be non-negative")
        return val

    @validates('is_primary_service')
    def validate_is_primary_service(self, key: str, value):
        if value is None:
            return value
        if not isinstance(value, bool):
            raise AppValidationError('is_primary_service must be a boolean')
        return value

    @validates('applicability')
    def validate_applicability(self, key: str, value: str | None):
        if value is None:
            return value
        if not isinstance(value, str):
            raise AppValidationError(f'{key} must be a string')
        return value

    @validates('transportation_leg')
    def validate_transportation_leg(self, key: str, value: int | None):
        if value is None:
            return value
        if not isinstance(value, int):
            raise AppValidationError(f'{key} must be an integer')
        return value


