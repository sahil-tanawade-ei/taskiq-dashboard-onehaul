from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.tenant_api_router import TenantApiRouter

from app.services.tenant.schemas.get_tenant_preference_details import GetTenantPreferenceDetailsRequest, GetTenantPreferenceDetailsResponse
from app.services.tenant.commands.get_tenant_preference_details import GetTenantPreferenceDetails

router = TenantApiRouter()


@router.get("/get_tenant_preference_details", response_model=GetTenantPreferenceDetailsResponse)
async def update_tenant_user_navigation_preferences(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto = GetTenantPreferenceDetailsRequest()
        update_tenant_user_service = GetTenantPreferenceDetails(request_dto=request_dto, db_session=db_session)

        response = await update_tenant_user_service.run()
        return response
