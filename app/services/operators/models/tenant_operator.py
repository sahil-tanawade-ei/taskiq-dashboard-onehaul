from sqlalchemy import Column, Integer, String, Float, ARRAY, Boolean
from sqlalchemy.orm import validates
from utility_app.constants.enums.operator_enums import OperatorType

from app.constants.enums.tenant_operator import TenantOperatorState
from app.extensions.base_model_mixin import PrimaryDbBaseModel


class TenantOperator(PrimaryDbBaseModel):
    __tablename__ = "tenant_operators"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    code = Column(String, nullable=False)
    code_type = Column(String, nullable=False)
    logo_url = Column(String, nullable=True)
    is_novcc = Column(Boolean, nullable=False, default=False, index=True)
    is_vocc = Column(Boolean, nullable=False, default=False, index=True)
    website_url = Column(String, nullable=True)
    state = Column(String, nullable=False)
    utility_operator_id = Column(Integer, nullable=True, index=True)

    def __repr__(self) -> str:
        return (f"<TenantOperator(id={self.id}, name={self.name}, type={self.type}, "
                f"code={self.code}, code_type={self.code_type}, logo_url={self.logo_url}, "
                f"is_novcc={self.is_novcc}, is_vocc={self.is_vocc}, "
                f"website_url={self.website_url}, state={self.state})>")

    @validates("state")
    def validate_state(self, key, value):
        if value not in TenantOperatorState._value2member_map_:
            raise ValueError("Invalid state value")
        return value

    @validates("type")
    def validate_type(self, key, value):
        if value not in OperatorType._value2member_map_:
            raise ValueError("Invalid operator type")
        return value
