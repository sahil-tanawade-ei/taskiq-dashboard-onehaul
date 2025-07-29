from sqlalchemy import Column, Integer, String, Float, ARRAY, Boolean
from sqlalchemy.orm import validates

from app.constants.enums.tenant_commodity_enums import TenantCommodityState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantCommodity(PrimaryDbBaseModel):
    __tablename__ = "tenant_commodities"

    id = Column(Integer, primary_key=True, index=True)
    code_type = Column(String)
    code_source = Column(String)
    section = Column(String)
    chapter = Column(String)
    heading = Column(String)
    sub_heading = Column(String)
    code = Column(String, nullable=False)
    description = Column(String, nullable=True)
    is_potential_dg = Column(Boolean)
    un_number = Column(String, nullable=True)
    na_number = Column(String, nullable=True)
    dg_class = Column(String, nullable=True)
    dg_subclass = Column(String, nullable=True)
    packing_type = Column(String, nullable=True)
    state = Column(String, nullable=False, index=True)
    utility_commodity_id = Column(Integer, nullable=True, index=True)

    def __repr__(self) -> str:
        return f"<TenantCommodity(id={self.id}, code={self.code}, state={self.state})>"

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantCommodityState._value2member_map_:
            raise ValueError("Invalid state value")
        return value
