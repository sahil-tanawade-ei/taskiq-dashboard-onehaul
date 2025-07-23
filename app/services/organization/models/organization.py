
from sqlalchemy import Column, Integer, String

from app.constants.enums.organization_enums import OrganizationState

from app.extensions.base_model_mixin import PrimaryDbBaseModel



class Organization(PrimaryDbBaseModel):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    legal_name = Column(String, nullable=False)
    trade_name = Column(String, nullable=False)
    country_id = Column(Integer, nullable=False)
    state = Column(String, default=OrganizationState.ACTIVE.value, nullable=True, index=True)








