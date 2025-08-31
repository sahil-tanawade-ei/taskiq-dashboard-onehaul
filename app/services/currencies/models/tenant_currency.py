from sqlalchemy import Boolean, Column, Integer, String, ARRAY
from sqlalchemy.orm import validates

from app.constants.enums.currency_enums import TenantCurrencyState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCurrency(PrimaryDbBaseModel):
    __tablename__ = "tenant_currencies"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    alphabetic_code = Column(String, nullable=True)
    numeric_code = Column(String, nullable=True)
    symbol = Column(String, nullable=True)
    minor_unit = Column(Integer, nullable=True)
    state = Column(String, nullable=False)
    entity = Column(String)
    fractional_unit = Column(String)
    number_to_basic = Column(Integer)
    country_code_alpha_2 = Column(String)
    utility_currency_id = Column(Integer, nullable=True)
    entity_flag = Column(String, nullable=True)
    other_entity_code = Column(ARRAY(String), nullable=True)
    central_bank = Column(String, nullable=True)


    def __repr__(self) -> str:
        return (
            f"<Currency("
            f"id={self.id!r}, "
            f"name={self.name!r}, "
            f"alphabetic_code={self.alphabetic_code!r}, "
            f"numeric_code={self.numeric_code!r}, "
            f"symbol={self.symbol!r}, "
            f"minor_unit={self.minor_unit!r}, "
            f"state={self.state!r}, "
            f"entity={self.entity!r}, "
            f"fractional_unit={self.fractional_unit!r}, "
            f"number_to_basic={self.number_to_basic!r}, "
            f"country_code_alpha_2={self.country_code_alpha_2!r}, "
            f"country_code_alpha_3={self.country_code_alpha_3!r}, "
            f"is_fund={self.is_fund!r}"
            f")>"
        )

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantCurrencyState._value2member_map_:
            raise ValueError("Invalid state value")
        return value
