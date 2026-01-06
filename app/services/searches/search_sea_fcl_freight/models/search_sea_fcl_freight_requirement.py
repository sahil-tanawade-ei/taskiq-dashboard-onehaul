from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceTerm

from app.constants.enums.searches_enums import SearchState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel

if TYPE_CHECKING:
    from app.services.commodities.models.tenant_commodity import TenantCommodity
    from app.services.locations.models.tenant_location import TenantLocation
    from app.services.searches.models.search import Search


class SearchSeaFclFreightRequirement(PrimaryDbBaseModel):
    __tablename__ = 'search_sea_fcl_freight_requirements'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    search_id: Mapped[int] = mapped_column(ForeignKey('searches.id'), nullable=False, index=True)
    service_term: Mapped[str] = mapped_column(String, nullable=False, index=True)

    origin_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    origin_leg1_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    origin_main_port_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)

    destination_main_port_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    destination_leg1_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    destination_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)

    commodity_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_commodities.id'), nullable=True, index=True)
    containers_attributes: Mapped[dict | list | None] = mapped_column(JSONB, nullable=True)
    container_type: Mapped[str] = mapped_column(String, nullable=True, index=False)
    cargo_weight: Mapped[float | None] = mapped_column(nullable=True, default=0.0)

    state: Mapped[str] = mapped_column(String, nullable=False, index=True, default=SearchState.ACTIVE.value)

    validity_start: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    base_currency: Mapped[str] = mapped_column(String, nullable=False, index=False)

    # relationships
    search: Mapped['Search'] = relationship('Search', foreign_keys=[search_id])
    origin_location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[origin_location_id])
    origin_leg1_location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[origin_leg1_location_id])
    origin_main_port: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[origin_main_port_id])
    destination_main_port: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[destination_main_port_id])
    destination_leg1_location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[destination_leg1_location_id])
    destination_location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[destination_location_id])
    commodity: Mapped['TenantCommodity'] = relationship('TenantCommodity', foreign_keys=[commodity_id])

    def __repr__(self) -> str:
        return (
            f"<SearchSeaFclFreightRequirement(id={self.id}, search_id={self.search_id}, service_term={self.service_term}, "
            f"origin={self.origin_location_id}, destination={self.destination_location_id})>"
        )

    @validates('service_term')
    def validate_service_term(self, key: str, value: str) -> str:
        """Allowed values: d2d, d2p, p2d, p2p (case-insensitive)."""
        if value is None:
            raise AppValidationError('service_term must be provided')
        val = value.lower()
        allowed = ServiceTerm.__members__.values()
        if val not in allowed:
            raise AppValidationError(f"Invalid service_term: {value}. Allowed: {', '.join(sorted(allowed))}")
        return val

    @validates('containers_attributes')
    def validate_containers_attributes(self, key: str, value):
        """Expect a list of container descriptors (e.g. type strings or dicts). Max 3 entries."""
        if value is None:
            return value
        # Accept list only for clarity
        if not isinstance(value, (list, tuple)):
            raise AppValidationError('containers_attributes must be a list/array of container descriptors')
        if len(value) > 3:
            raise AppValidationError('At most 3 container types are allowed in containers_attributes')
        return value

    @validates('validity_end')
    def validate_validity_dates(self, key: str, value: datetime | None):
        if value is None:
            return value
        # if start is set, ensure end >= start
        start = getattr(self, 'validity_start', None)
        if start and isinstance(start, datetime) and value < start:
            raise AppValidationError('validity_end must be greater than or equal to validity_start')
        return value
