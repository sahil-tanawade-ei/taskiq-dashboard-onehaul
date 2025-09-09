from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.tenant_api_router import TenantApiRouter

from app.services.tenant.schemas.get_tenant_preference_details import GetTenantPreferenceDetailsRequest, GetTenantPreferenceDetailsResponse
from app.services.tenant.commands.get_tenant_preference_details import GetTenantPreferenceDetails

router = TenantApiRouter()


@router.get("/get_tenant_preference_details", response_model=GetTenantPreferenceDetailsResponse)
async def get_tenant_preference_details(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        tenant_id = request.state.current_tenant_user.get('tenant_id')

        request_dto = GetTenantPreferenceDetailsRequest(tenant_id=tenant_id)
        tenant_preferences = GetTenantPreferenceDetails(request_dto=request_dto, db_session=db_session)

        response = await tenant_preferences.run()
        return response
