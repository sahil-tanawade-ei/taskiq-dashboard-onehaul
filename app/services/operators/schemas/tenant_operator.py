from utility_app.services.operators.schemas.operator import BaseOperatorSchema

from app.constants.enums.operator_enums import OperatorType, TenantOperatorState


class BaseTenantOperator(BaseOperatorSchema):
    utility_operator_id: int | list[int] | None = None


class TenantOperatorCreate(BaseTenantOperator):
    state: TenantOperatorState = TenantOperatorState.ACTIVE
    utility_operator_id: int | None = None


class TenantOperatorRead(BaseTenantOperator):
    id: int
    state: TenantOperatorState

class TenantOperatorReadSummary(BaseTenantOperator):
    id: int
    name: str
    type: OperatorType
    abbreviation: str | None = None
    logo: str | None = None
