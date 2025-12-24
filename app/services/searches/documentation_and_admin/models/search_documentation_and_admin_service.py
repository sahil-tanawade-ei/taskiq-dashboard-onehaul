from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey, Integer, String, Index, and_, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates, foreign
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.searches.models.search_service_charge import SearchServicesCharge
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import \
    SearchPortAndTerminalChargesService

if TYPE_CHECKING:
    from app.services.locations.models.tenant_location import TenantLocation


class SearchDocumentationAndAdminChargesService(PrimaryDbBaseModel):
    __tablename__ = 'search_documentation_and_admin_charges_services'

    ##indexes

    __table_args__ = (
        Index('ix_search_docs_&_admin_services_primary_service_type_state', 'primary_service_id', 'primary_service_type', 'state'),
    )


    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    location_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_locations.id'), nullable=True, index=True)
    primary_service_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    total_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_amount_currency: Mapped[str | None] = mapped_column(String, nullable=True)

    is_primary_service: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    primary_service_type: Mapped[str | None] = mapped_column(String, nullable=True, index=False)
    applicability: Mapped[str | None] = mapped_column(String, nullable=True, index=False)

    all_services_total_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    all_services_total_amount_currency: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=True, index=True)
    # Relationships
    location: Mapped['TenantLocation'] = relationship('TenantLocation', foreign_keys=[location_id])

    operator_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_operators.id'), nullable=True, index=False)
    service_provider_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=False)
    validity_start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_basis: Mapped[str] = mapped_column(String, nullable=True)


    charges = relationship(
        "SearchServicesCharge",
        primaryjoin=lambda: and_(
            foreign(SearchServicesCharge.service_id)
            == SearchDocumentationAndAdminChargesService.id,
            SearchServicesCharge.service_type == ServiceType.DOCUMENTS_AND_ADMIN.value,
        ),
        viewonly=True,
        uselist=True,
    )


    def __repr__(self) -> str:
        return (
            f"<SearchDocumentationAndAdminChargesService(id={self.id}, location_id={self.location_id}, "
            f"primary_service_id={self.primary_service_id}, total_amount={self.total_amount})>, "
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

    @validates('total_amount_currency', 'all_services_total_amount_currency')
    def validate_currency_strings(self, key: str, val: str | None):
        if val is None:
            return val
        if not isinstance(val, str):
            raise AppValidationError(f"{key} must be a string")
        return val

