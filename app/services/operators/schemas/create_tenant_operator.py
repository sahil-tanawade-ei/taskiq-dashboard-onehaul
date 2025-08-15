from app.constants.enums.operator_enums import OperatorType, TenantOperatorState

from app.extensions.base_schema import BaseSchema


class CreateTenantOperatorRequest(BaseSchema):
    name: str
    type: OperatorType
    abbreviation: str | None = None
    parent_company: str | None = None
    website_link: str | None = None
    logo: str | None = None
    state: str | None = TenantOperatorState.ACTIVE
    utility_operator_id: int | None = None

class CreateTenantOperatorResponse(BaseSchema):
    id: int
