from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import validates, Relationship

from app.constants.enums.rms_enums import SeaFclFreightRateChargeSate
from app.core.error_handler import AppValidationError
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class SeaFclFreightRateCharge(PrimaryDbBaseModel):
    __tablename__ = "sea_fcl_freight_rate_charges"

    id = Column(Integer, primary_key=True)
    sea_fcl_freight_rate_id = Column(Integer, ForeignKey('sea_fcl_freight_rates.id'), nullable=False, index=True)
    charge_code = Column(String, nullable=False)
    charge_code_id = Column(Integer, ForeignKey('tenant_charge_codes.id'), nullable=False)
    currency_id = Column(Integer, ForeignKey('tenant_currencies.id'), nullable=False)
    unit = Column(String, nullable=False)
    value = Column(Integer, nullable=False)
    included_charge_ids = Column(String, nullable=True)
    state = Column(String, nullable=False, index=True)

    sea_fcl_freight_rate = Relationship("SeaFclFreightRate", back_populates="charges")

    def __repr__(self):
        return (f"<SeaFclFreightRateCharge(id={self.id}, sea_fcl_freight_rate_id={self.sea_fcl_freight_rate_id}, "
                f"charge_code={self.charge_code}, charge_code_id={self.charge_code_id}, "
                f"currency_id={self.currency_id}, unit={self.unit}, value={self.value}, "
                f"included_charge_ids={self.included_charge_ids}, state={self.state})>")

    @validates("state")
    def validate_state(self, key, value):
        if value not in SeaFclFreightRateChargeSate._value2member_map_:
            raise AppValidationError(f"State {value} is not valid")
