from sqlalchemy import ARRAY, Boolean, Float, ForeignKey, Integer, String, and_
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, foreign, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.searches.document_and_admin.models.search_document_and_admin_service import (
    SearchDocumentAndAdminService,
)
from app.services.searches.haulage_fcl_freight.models.search_haulage_fcl_freight_service import (
    SearchHaulageFclFreightService,
)
from app.services.searches.models.search_service_charge import SearchServicesCharge
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import (
    SearchPortAndTerminalService,
)

# Import the rate card model module at runtime so the mapped class is registered
# before SQLAlchemy resolves relationships. This avoids mapper init order issues.
from app.services.searches.search_sea_fcl_freight.models import (
    search_sea_fcl_freight_rate_cards as _rate_card_module,
)


class SearchSeaFclFreightService(PrimaryDbBaseModel):
    __tablename__ = 'search_sea_fcl_freight_services'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    rate_card_id: Mapped[int] = mapped_column(ForeignKey('search_sea_fcl_freight_rate_cards.id'), nullable=False,
                                              index=True)

    origin_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    destination_location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True,
                                                                index=True)

    movement_type: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    movement_via_location_ids: Mapped[list[int] | None] = mapped_column(ARRAY(Integer), nullable=True)

    operator_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_operators.id'), nullable=True, index=True)
    service_provider_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    total_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_amount_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    is_primary_service: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    all_services_total_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    all_services_total_amount_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    origin_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    destination_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    container_size: Mapped[str] = mapped_column(String, nullable=False)

    container_type: Mapped[str] = mapped_column(String, nullable=False)
    containers_count: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    container_id: Mapped[int] = mapped_column(ForeignKey("tenant_containers.id"), nullable=False, index=False)

    rate_source_id: Mapped[int | None] = mapped_column(Integer, nullable=False, index=False)
    rate_source_type: Mapped[str | None] = mapped_column(String, nullable=False, index=False)

    state: Mapped[str] = mapped_column(String, nullable=False, index=False)

    base_margin_attributes: Mapped[dict | None] = mapped_column(JSONB, nullable=False, default=dict())
    general_margin_attributes: Mapped[dict | None] = mapped_column(JSONB, nullable=False, default=dict())

    included_services: Mapped[list[str]] = mapped_column(ARRAY(String),
                                                         nullable=False,
                                                         server_default="{}"
                                                         )

    # Relationships
    container: Mapped["TenantContainer"] = relationship(foreign_keys=[container_id])

    rate_card: Mapped['SearchSeaFclFreightRateCard'] = relationship(
        _rate_card_module.SearchSeaFclFreightRateCard,
        foreign_keys=[rate_card_id],
        back_populates="sea_fcl_freight_services",
    )

    origin_location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[origin_location_id])

    destination_location: Mapped['TenantLocation'] = relationship('TenantLocation',
                                                                  foreign_keys=[destination_location_id])
    operator: Mapped['TenantOperator'] = relationship('TenantOperator', foreign_keys=[operator_id])

    port_and_terminal_services = relationship(
        "SearchPortAndTerminalService",
        primaryjoin=lambda: and_(
            foreign(SearchPortAndTerminalService.primary_service_id)
            == SearchSeaFclFreightService.id,
            SearchPortAndTerminalService.primary_service_type
            == ServiceType.SEA_FCL_FREIGHT.value,
        ),
        viewonly=True,
        uselist=True,
    )

    document_and_admin_services = relationship(
        "SearchDocumentAndAdminService",
        primaryjoin=lambda: and_(
            foreign(SearchDocumentAndAdminService.primary_service_id)
            == SearchSeaFclFreightService.id, SearchDocumentAndAdminService.primary_service_type ==
            ServiceType.SEA_FCL_FREIGHT.value,
        ),
        viewonly=True,
        uselist=True,
    )

    haulage_fcl_freight_services = relationship(
        "SearchHaulageFclFreightService",
        primaryjoin=lambda: and_(
            foreign(SearchHaulageFclFreightService.primary_service_id)
            == SearchSeaFclFreightService.id,
            SearchHaulageFclFreightService.primary_service_type == ServiceType.SEA_FCL_FREIGHT.value,
        ),
        viewonly=True,
        uselist=True,
    )

    charges = relationship(
        "SearchServicesCharge",
        primaryjoin=lambda: and_(
            foreign(SearchServicesCharge.service_id)
            == SearchSeaFclFreightService.id,
            SearchServicesCharge.service_type == ServiceType.SEA_FCL_FREIGHT.value,
        ),
        viewonly=True,
        uselist=True,
    )

    def __repr__(self) -> str:
        return (
            f"<SearchSeaFclFreightService(id={self.id}, rate_card_id={self.rate_card_id}, "
            f"origin={self.origin_location_id}, destination={self.destination_location_id})>"
        )

    @validates('movement_via_location_ids')
    def validate_movement_via_location_ids(self, key: str, value):
        if value is None:
            return value
        if not isinstance(value, (list, tuple)):
            raise AppValidationError('movement_via_location_ids must be an array of integers')
        for v in value:
            if not isinstance(v, int):
                raise AppValidationError('movement_via_location_ids must contain only integers')
        return list(value)

    @validates('total_amount', 'all_services_total_amount')
    def validate_amounts(self, key: str, value):
        if value is None:
            return value
        try:
            # ensure numeric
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

    @validates('movement_type')
    def validate_movement_type(self, key: str, value: str | None):
        if value is None:
            return value
        if not isinstance(value, str):
            raise AppValidationError('movement_type must be a string')
        return value
