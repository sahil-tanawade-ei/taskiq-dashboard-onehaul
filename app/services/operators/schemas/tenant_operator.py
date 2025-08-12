from utility_app.constants.enums.operator_enums import OperatorType
from utility_app.extensions.base_schema import BaseSchema

from app.constants.enums.operator_enums import TenantOperatorState


class BaseTenantOperator(BaseSchema):
    name: str
    type: OperatorType
    code: str
    code_type: str
    logo_url: str | None = None
    is_novcc: bool = False
    is_vocc: bool = False
    website_url: str | None = None


class TenantOperatorCreate(BaseTenantOperator):
    state: TenantOperatorState = TenantOperatorState.ACTIVE
    utility_operator_id: int | None = None


class TenantOperatorRead(BaseTenantOperator):
    id: int
    state: TenantOperatorState

class TenantOperatorReadSummary(BaseSchema):
    id: int
    name: str
    type: OperatorType
    logo_url: str | None = None
    code: str
