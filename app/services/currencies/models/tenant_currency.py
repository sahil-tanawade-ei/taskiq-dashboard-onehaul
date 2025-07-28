from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import validates

from app.constants.enums.tenant_currency_enums import TenantCurrencyState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCurrency(PrimaryDbBaseModel):
    __tablename__ = "tenant_currencies"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    alphabetic_code = Column(String, nullable=False)
    numeric_code = Column(String, nullable=False)
    symbol = Column(String, nullable=True)
    country_code = Column(String, nullable=False)
    minor_unit = Column(Integer, nullable=False)
    state = Column(String, nullable=False, index=True)
    utility_currency_id = Column(Integer, nullable=True, index=True)

    def __repr__(self) -> str:
        return (f"<TenantCurrency(id={self.id}, name={self.name}, alphabetic_code={self.alphabetic_code}, "
                f"numeric_code={self.numeric_code}, symbol={self.symbol}, country_code={self.country_code}, "
                f"minor_unit={self.minor_unit}, state={self.state})>")

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantCurrencyState._value2member_map_:
            raise ValueError("Invalid state value")
        return value
