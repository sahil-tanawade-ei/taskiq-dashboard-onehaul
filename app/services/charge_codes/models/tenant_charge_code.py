from sqlalchemy import Column, Integer, String, Boolean, ARRAY
from sqlalchemy.orm import validates
from utility_app.constants.enums.charge_code_enums import ApplicableUnitTypes, ChargeCodeState

from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantChargeCode(PrimaryDbBaseModel):
    __tablename__ = "tenant_charge_codes"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    code = Column(String, nullable=False)
    service_type = Column(String, nullable=False, index=True)
    applicable_units = Column(ARRAY(String), nullable=True)
    default_unit = Column(String, nullable=False)
    is_mandatory = Column(Boolean, nullable=False, default=False, index=True)
    trade_type = Column(String, nullable=False)
    incoterm = Column(String, nullable=True)
    state = Column(String, nullable=False, index=True)
    utility_charge_code_id = Column(Integer, nullable=True, index=True)

    def __repr__(self) -> str:
        return f"<ChargeCode(id={self.id}, name={self.name}, code={self.code}, service_type={self.service_type}, " \
               f"default_unit={self.default_unit}, is_mandatory={self.is_mandatory}, trade_type={self.trade_type}, " \
               f"incoterm={self.incoterm}, state={self.state})>"

    @validates("default_unit")
    def validate_default_unit(self, key, value):
        if value not in ApplicableUnitTypes._value2member_map_:
            raise ValueError("Invalid default unit")
        return value

    @validates("applicable_units")
    def validate_applicable_units(self, key, value):
        valid_units = ApplicableUnitTypes._value2member_map_

        if not all(unit in valid_units for unit in value):
            raise ValueError("Invalid applicable unit(s)")
        return value

    @validates("state")
    def validate_state(self, key, value):
        if value not in ChargeCodeState._value2member_map_:
            raise ValueError("Invalid state value")
        return value
