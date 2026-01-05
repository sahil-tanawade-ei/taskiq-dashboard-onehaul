from app.extensions.base_schema import BaseSchema
from app.constants.enums.oh_admin_enums import ResourceFunction

class GetTenantUserReportingManagerIdsRequest(BaseSchema):
    user_id: int
    functional_mapping_id: int
    role_function: ResourceFunction


class GetTenantUserReportingManagerIdsResponse(BaseSchema):
    reporting_manager_ids: list[int]

