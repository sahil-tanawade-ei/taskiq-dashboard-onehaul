from fastapi import Request

from app.db.transaction import transaction
from app.services.tenant.commands.update_tenant_user_preference import UpdateTenantUserPreference
from app.services.tenant.schemas.update_tenant_user_nav_preference import (
    UpdateTenantUserNavigationPreferenceRequest,
    UpdateTenantUserNavigationPreferenceResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

<<<<<<< HEAD
from app.services.tenant.schemas.update_tenant_user_nav_preference_schema import \
    UpdateTenantUserNavigationPreferenceRequest, UpdateTenantUserNavigationPreferenceResponse
from fastapi import Request

=======
>>>>>>> baf4dfa9b952e8f6134be52e38964dab6d08b6e2
router = TenantApiRouter()


@router.post("/update_tenant_user_navigation_preferences", response_model=UpdateTenantUserNavigationPreferenceResponse)
async def update_tenant_user_navigation_preferences(request: Request,
                                                    request_dto: UpdateTenantUserNavigationPreferenceRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto.tenant_user_id = request.state.tenant_user_id

        for pref in request_dto.preferences:
            request_dto.preferences[pref].tenant_user_id = request.state.tenant_user_id

        update_tenant_user_service = UpdateTenantUserPreference(request_dto=request_dto, db_session=db_session)

        response = await update_tenant_user_service.execute()
        return response
