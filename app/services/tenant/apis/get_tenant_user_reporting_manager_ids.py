from fastapi import Query
from starlette.requests import Request

from app.constants.enums.oh_admin_enums import ResourceFunction
from app.services.tenant.commands.get_tenant_user_reporting_manager_ids import (
    GetTenantUserReportingManagerIds,
)
from app.services.tenant.schemas.get_tenant_user_reporting_manager_ids import (
    GetTenantUserReportingManagerIdsRequest,
    GetTenantUserReportingManagerIdsResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.get("/get_tenant_user_reporting_manager_ids", response_model=GetTenantUserReportingManagerIdsResponse)
async def get_tenant_user_reporting_manager_ids(
    request: Request,
    user_id: int = Query(..., description="ID of the user"),
    functional_mapping_id: int = Query(..., description="ID of the functional mapping"),
    role_function: ResourceFunction = Query(..., description="Role function filter")
):
    db_session = request.state.db_session
    request_dto = GetTenantUserReportingManagerIdsRequest(
        user_id=user_id,
        functional_mapping_id=functional_mapping_id,
        role_function=role_function
    )
    return await GetTenantUserReportingManagerIds(request_dto=request_dto, db_session=db_session).run()

