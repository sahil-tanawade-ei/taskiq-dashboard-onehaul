from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.rms_enums import (
    SeaFclFreightRateValidityBasis,
    SeaFclFreightRateVersionState,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRateVersion(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rate_versions"

    id: Mapped[int] = mapped_column(primary_key=True)
    sea_fcl_freight_rate_id: Mapped[int] = mapped_column(
        ForeignKey("sea_fcl_freight_rates.id"), nullable=False, index=True
    )
    version_number: Mapped[float] = mapped_column(nullable=False)
    validity_start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    validity_basis: Mapped[str] = mapped_column(String, nullable=True)
    origin_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    destination_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    origin_storage_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    destination_storage_free_days: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    remarks: Mapped[str | None] = mapped_column(String, nullable=True)

    # =================== Relationships =====================
    sea_fcl_freight_rate: Mapped["SeaFclFreightRate"] = relationship(foreign_keys=[sea_fcl_freight_rate_id])
    services: Mapped[list["SeaFclFreightRateService"]] = relationship(
        "SeaFclFreightRateService",
        back_populates="sea_fcl_freight_rate_version",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return (
            f"<SeaFclFreightRateVersion(id={self.id}, sea_fcl_freight_rate_id={self.sea_fcl_freight_rate_id}, "
            f"version_number={self.version_number}, validity_start_date={self.validity_start_date}, "
            f"validity_end_date={self.validity_end_date}, validity_basis={self.validity_basis}, "
            f"state={self.state})>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in SeaFclFreightRateVersionState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value

    @validates("validity_basis")
    def validate_validity_basis(self, key, value: str) -> str:
        if value not in SeaFclFreightRateValidityBasis._value2member_map_:
            raise AppValidationError(f"Validity basis {value} is not valid")
        return value
