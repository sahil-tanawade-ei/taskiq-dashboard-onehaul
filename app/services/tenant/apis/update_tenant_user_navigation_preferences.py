from fastapi import Request

from app.db.transaction import transaction
from app.services.tenant.commands.update_tenant_user_preference import UpdateTenantUserPreference
from app.services.tenant.schemas.update_tenant_user_nav_preference_schema import (
    UpdateTenantUserNavigationPreferenceRequest,
    UpdateTenantUserNavigationPreferenceResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post(
    "/update_tenant_user_navigation_preferences",
    response_model=UpdateTenantUserNavigationPreferenceResponse
)
async def update_tenant_user_navigation_preferences(
        request: Request, request_dto: UpdateTenantUserNavigationPreferenceRequest
):
    db_session = request.state.db_session

    async with transaction(db_session):
        request_dto.tenant_user_id = request.state.current_tenant_user['id']

        for pref in request_dto.preferences:
            request_dto.preferences[pref].tenant_user_id = request.state.current_tenant_user['id']

        request_dto.invalidate_user_session_cache = True

        request_dto.session_id = request.state.session_id
        request_dto.user_id = request.state.user_id

        update_tenant_user_service = UpdateTenantUserPreference(request_dto=request_dto, db_session=db_session)

        response = await update_tenant_user_service.run()
        return response
