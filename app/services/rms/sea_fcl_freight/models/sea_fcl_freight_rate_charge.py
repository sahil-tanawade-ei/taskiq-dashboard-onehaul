import uuid

from sqlalchemy import ARRAY, ForeignKey, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.constants.enums.rms_enums import SeaFclFreightRateChargeState
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRateCharge(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rate_charges"

    id: Mapped[int] = mapped_column(primary_key=True)
    sea_fcl_freight_rate_id: Mapped[int] = mapped_column(
        ForeignKey('sea_fcl_freight_rates.id'), nullable=False, index=True
    )

    sea_fcl_freight_rate_service_id: Mapped[int] = mapped_column(
        ForeignKey('sea_fcl_freight_rate_services.id'), nullable=False, index=True
    )

    charge_code: Mapped[str] = mapped_column(String, nullable=False)
    charge_code_id: Mapped[int] = mapped_column(ForeignKey('tenant_charge_codes.id'), nullable=False)
    currency: Mapped[str] = mapped_column(String, nullable=True)
    unit: Mapped[str] = mapped_column(String, nullable=True)
    value: Mapped[int] = mapped_column(nullable=True)
    included_charge_ids: Mapped[list[int] | None] = mapped_column(ARRAY(Integer), nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)
    reference_id: Mapped[uuid.UUID] = mapped_column(Uuid, default=uuid.uuid4, nullable=False, index=True)
    is_included: Mapped[bool] = mapped_column(nullable=True, default=False)

    # =================== Relationships =====================
    sea_fcl_freight_rate: Mapped["SeaFclFreightRate"] = relationship(back_populates="charges")
    sea_fcl_freight_rate_service: Mapped["SeaFclFreightRateService"] = relationship(
        foreign_keys=[sea_fcl_freight_rate_service_id], back_populates="sea_fcl_freight_rate_charges"
    )

    tenant_charge_code: Mapped["TenantChargeCode"] = relationship(foreign_keys=[charge_code_id])

    def __repr__(self) -> str:
        return (
            f"<SeaFclFreightRateCharge(id={self.id}, sea_fcl_freight_rate_id={self.sea_fcl_freight_rate_id}, "
            f"charge_code={self.charge_code}, charge_code_id={self.charge_code_id}, "
            f"currency={self.currency}, unit={self.unit}, value={self.value}, "
            f"included_charge_ids={self.included_charge_ids}, state={self.state})>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in SeaFclFreightRateChargeState._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value
