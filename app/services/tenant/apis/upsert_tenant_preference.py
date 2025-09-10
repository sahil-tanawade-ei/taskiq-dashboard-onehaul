from starlette.requests import Request

from app.services.tenant.commands.upsert_tenant_preference import UpsertTenantPreference
from app.services.tenant.schemas.upsert_tenant_preference_schema import (
    UpsertTenantPreferenceRequest,
    UpsertTenantPreferenceResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/upsert_tenant_preference", response_model=UpsertTenantPreferenceResponse)
async def upsert_tenant_preference(request: Request, request_dto: UpsertTenantPreferenceRequest):
    db_session = request.state.db_session
    tenant_id = request.state.current_tenant_user['tenant_id']
    request_dto.tenant_id = tenant_id
    return await UpsertTenantPreference(request_dto=request_dto, db_session=db_session).run()
