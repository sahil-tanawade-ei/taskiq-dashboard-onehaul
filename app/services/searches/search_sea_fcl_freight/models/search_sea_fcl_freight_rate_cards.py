from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.searches.models.search import Search
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_requirement import (
    SearchSeaFclFreightRequirement,
)


class SearchSeaFclFreightRateCard(PrimaryDbBaseModel):
    __tablename__ = "search_sea_fcl_freight_rate_cards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    search_id: Mapped[int] = mapped_column(
        ForeignKey("searches.id"), nullable=False, index=True
    )
    requirement_id: Mapped[int] = mapped_column(
        ForeignKey("search_sea_fcl_freight_requirements.id"),
        nullable=False,
        index=True,
    )

    transit_time: Mapped[int | None] = mapped_column(Integer, nullable=True)

    validity_start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_basis: Mapped[str] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False)

    exchange_rates: Mapped[dict | None] = mapped_column(JSONB, nullable=False, default=dict())
    operator_id: Mapped[int | None] = mapped_column(ForeignKey('tenant_operators.id'), nullable=True, index=True)

    total_landed_cost: Mapped[float | None] = mapped_column(Integer, nullable=False, default=0)

    # relationships: reference actual class objects for robust resolution
    search: Mapped["Search"] = relationship(
        Search,
        foreign_keys=[search_id],
    )

    operator: Mapped['TenantOperator'] = relationship('TenantOperator', foreign_keys=[operator_id])

    requirement: Mapped["SearchSeaFclFreightRequirement"] = relationship(
        SearchSeaFclFreightRequirement,
        foreign_keys=[requirement_id],
    )

    # one-to-many relationship to the corresponding routes
    routes: Mapped[list["SearchSeaFclFreightRoute"]] = relationship(
        "SearchSeaFclFreightRoute",
        back_populates="rate_card",
        uselist=True,
    )

    # one-to-many relationship to the services belonging to this rate card
    sea_fcl_freight_services: Mapped[list["SearchSeaFclFreightService"]] = relationship(
        "SearchSeaFclFreightService",
        back_populates="rate_card",
        uselist=True,
    )

    def __repr__(self) -> str:
        return (
            f"<SearchSeaFclFreightRateCard("
            f"id={self.id}, "
            f"search_id={self.search_id}, "
            f"requirement_id={self.requirement_id}, "
            f"transit_time={self.transit_time})>"
        )

    @validates("transit_time")
    def validate_transit_time(self, key: str, value: int | None) -> int | None:
        if value is None:
            return value
        if not isinstance(value, int):
            raise AppValidationError("transit_time must be an integer")
        if value < 0:
            raise AppValidationError("transit_time must be non-negative")
        return value

