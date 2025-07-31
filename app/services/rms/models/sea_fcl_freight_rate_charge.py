from sqlalchemy.orm import Mapped, mapped_column, validates, relationship
from sqlalchemy import Integer, ForeignKey, String

from app.constants.enums.rms_enums import SeaFclFreightRateChargeSate
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel
from app.services.rms.models.sea_fcl_freight_rate import SeaFclFreightRate


class SeaFclFreightRateCharge(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rate_charges"

    id: Mapped[int] = mapped_column(primary_key=True)
    sea_fcl_freight_rate_id: Mapped[int] = mapped_column(ForeignKey('sea_fcl_freight_rates.id'), nullable=False, index=True)
    charge_code: Mapped[str] = mapped_column(String, nullable=False)
    charge_code_id: Mapped[int] = mapped_column(ForeignKey('tenant_charge_codes.id'), nullable=False)
    currency_id: Mapped[int] = mapped_column(ForeignKey('tenant_currencies.id'), nullable=False)
    unit: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[int] = mapped_column(nullable=False)
    included_charge_ids: Mapped[str | None] = mapped_column(String, nullable=True)
    state: Mapped[str] = mapped_column(String, nullable=False, index=True)

    # Relationships
    sea_fcl_freight_rate: Mapped[SeaFclFreightRate] = relationship(back_populates="charges")

    def __repr__(self) -> str:
        return (
            f"<SeaFclFreightRateCharge(id={self.id}, sea_fcl_freight_rate_id={self.sea_fcl_freight_rate_id}, "
            f"charge_code={self.charge_code}, charge_code_id={self.charge_code_id}, "
            f"currency_id={self.currency_id}, unit={self.unit}, value={self.value}, "
            f"included_charge_ids={self.included_charge_ids}, state={self.state})>"
        )

    @validates("state")
    def validate_state(self, key, value: str) -> str:
        if value not in SeaFclFreightRateChargeSate._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
        return value
