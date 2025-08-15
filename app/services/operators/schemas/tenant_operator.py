
from utility_app.services.operators.schemas.operator import (
    OperatorCreate as utility_operator_create,
)

from app.constants.enums.operator_enums import TenantOperatorState


class BaseTenantOperator(utility_operator_create):
    pass

class TenantOperatorCreate(BaseTenantOperator):
    state: TenantOperatorState = TenantOperatorState.ACTIVE
    utility_operator_id: int | None = None


class TenantOperatorRead(BaseTenantOperator):
    id: int
    state: TenantOperatorState
