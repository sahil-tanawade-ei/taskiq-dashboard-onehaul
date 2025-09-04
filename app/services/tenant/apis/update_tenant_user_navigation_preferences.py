from app.db.transaction import transaction
from app.services.tenant.commands.update_tenant_user_preference_schema import UpdateTenantUserPreference
from app.services.tenant.tenant_api_router import TenantApiRouter

from app.services.tenant.schemas.update_tenant_user_nav_preference import \
    UpdateTenantUserNavigationPreferenceRequest, UpdateTenantUserNavigationPreferenceResponse
from fastapi import Request

router = TenantApiRouter()


@router.post("/update_tenant_user_navigation_preferences", response_model=UpdateTenantUserNavigationPreferenceResponse)
async def update_tenant_user_navigation_preferences(request: Request,
                                                    request_dto: UpdateTenantUserNavigationPreferenceRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        update_tenant_user_service = UpdateTenantUserPreference(request_dto=request_dto, db_session=db_session)

        response = await update_tenant_user_service.execute()
        return response
