from utility_app.constants.enums.operator_enums import OperatorType
from utility_app.extensions.base_schema import BaseSchema

from app.constants.enums.operator_enums import TenantOperatorState
from utility_app.services.operators.schemas.operator import OperatorCreate as utility_operator_create

class BaseTenantOperator(utility_operator_create):
    pass

class TenantOperatorCreate(BaseTenantOperator):
    state: TenantOperatorState = TenantOperatorState.ACTIVE
    utility_operator_id: int | None = None


class TenantOperatorRead(BaseTenantOperator):
    id: int
    state: TenantOperatorState
