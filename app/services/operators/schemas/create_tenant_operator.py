from utility_app.constants.enums.operator_enums import OperatorType

from app.extensions.base_schema import BaseSchema


class CreateTenantOperatorRequest(BaseSchema):
    name: str
    type: OperatorType
    code: str
    code_type: str
    logo_url: str | None = None
    is_novcc: bool = False
    is_vocc: bool = False
    website_url: str | None = None
    utility_operator_id: int | None = None


class CreateTenantOperatorResponse(BaseSchema):
    id: int
