from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from utility_app.constants.enums.global_enums import TradeType

from app.constants.enums.rms_enums import RateOneAssistMovementTerm, SeaFclFreightRateValidityBasis
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class RateOneAssistDetail(PrimaryDbBaseModel):
    __tablename__ = "rate_one_assist_details"

    id: Mapped[int] = mapped_column(primary_key=True)
    rate_detail_id: Mapped[int] = mapped_column(ForeignKey("rate_details.id"), nullable=False, index=True)
    trade_type: Mapped[str] = mapped_column(nullable=True)
    origin_country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    destination_country_id: Mapped[int] = mapped_column(ForeignKey("tenant_locations.id"), nullable=True)
    origin_movement_term: Mapped[str] = mapped_column(nullable=True)
    destination_movement_term: Mapped[str] = mapped_column(nullable=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("tenant_operators.id"), nullable=True)
    commodity_id: Mapped[int] = mapped_column(ForeignKey("tenant_commodities.id"), nullable=True)
    container_id: Mapped[int] = mapped_column(ForeignKey("tenant_containers.id"), nullable=True)
    validity_start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_basis: Mapped[str] = mapped_column(String, nullable=True)
    origin_location_type: Mapped[str] = mapped_column(String, nullable=True)
    destination_location_type: Mapped[str] = mapped_column(String, nullable=True)

    # ========== Relationships ==========
    rate_detail: Mapped["RateDetail"] = relationship(foreign_keys=[rate_detail_id])
    operator: Mapped["TenantOperator"] = relationship(foreign_keys=[operator_id])
    commodity: Mapped["TenantCommodity"] = relationship(foreign_keys=[commodity_id])
    container: Mapped["TenantContainer"] = relationship(foreign_keys=[container_id])
    origin_country: Mapped["TenantLocation"] = relationship(foreign_keys=[origin_country_id])
    destination_country: Mapped["TenantLocation"] = relationship(foreign_keys=[destination_country_id])

    def __repr__(self) -> str:
        return (
            f"<RateOneAssistDetail(id={self.id}, rate_detail_id={self.rate_detail_id}, "
            f"trade_type={self.trade_type}, origin_country_id={self.origin_country_id}, "
            f"destination_country_id={self.destination_country_id}, origin_movement_type={self.origin_movement_term}, "
            f"destination_movement_type={self.destination_movement_term}, operator_id={self.operator_id}, "
            f"commodity_id={self.commodity_id}, container_id={self.container_id}, "
            f"validity_start_date={self.validity_start_date}, validity_end_date={self.validity_end_date}, "
            f"validity_basis={self.validity_basis})>"
        )

    @validates("trade_type")
    def validate_trade_type(self, key, value: str) -> str:
        if value and value not in TradeType._value2member_map_:
            raise AppValidationError(details={"trade_type": f"Trade type {value} is not valid"})
        return value

    @validates("origin_movement_term", "destination_movement_term")
    def validate_origin_movement_term(self, key, value: str) -> str:
        allowed_terms = RateOneAssistMovementTerm._value2member_map_
        if value and value not in allowed_terms:
            raise AppValidationError(details={"origin_movement_term": f"Origin movement term {value} is not valid"})
        return value

    @validates("validity_basis")
    def validate_validity_basis(self, key, value: str) -> str:
        allowed_bases = SeaFclFreightRateValidityBasis._value2member_map_
        if value and value not in allowed_bases:
            raise AppValidationError(details={"validity_basis": f"Validity basis {value} is not valid"})
        return value
