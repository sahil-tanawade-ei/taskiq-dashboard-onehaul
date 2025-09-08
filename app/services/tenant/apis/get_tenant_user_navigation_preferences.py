from fastapi import Query, Request

from app.constants.enums.global_enums import PlatformModes
from app.constants.enums.tenant_user_preference_enums import TenantUserPreferenceAdminMode, TenantUserLogisticsMode, \
    TenantUserAnalyticsMode, TenantUserPreferenceTypeValue, TenantUserPreferenceApplicability
from app.db.transaction import transaction
from app.services.tenant.commands.get_tenant_user_navigation_preferences import (
    GetTenantUserNavPreference,
)
from app.services.tenant.schemas.get_tenant_user_nav_preference import (
    GetTenantUserNavPreferenceRequest,
    GetTenantUserNavPreferenceResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.get("/get_tenant_user_navigation_preferences", response_model=GetTenantUserNavPreferenceResponse)
async def get_tenant_user_navigation_preferences(request: Request,
                                                 include_entity: bool = Query(True)):
    db_session = request.state.db_session

    async with transaction(db_session):
        tenant_user_id = request.state.tenant_user_id

        request_dto = GetTenantUserNavPreferenceRequest(tenant_user_id=tenant_user_id, include_entity=include_entity)

        get_tenant_user_service = GetTenantUserNavPreference(request_dto=request_dto, db_session=db_session)

        response = await get_tenant_user_service.execute()

        type_to_enum = {
            TenantUserPreferenceTypeValue.ADMIN_CENTER.value: TenantUserPreferenceAdminMode,
            TenantUserPreferenceTypeValue.LOGISTICS.value: TenantUserLogisticsMode,
            TenantUserPreferenceTypeValue.ANALYTICS.value: TenantUserAnalyticsMode,
            TenantUserPreferenceTypeValue.NAVIGATION_MODE.value: PlatformModes,
        }

        preference_keys = {
            key: [e.value for e in enum_cls]
            for key, enum_cls in type_to_enum.items()
        }

        response.preference_keys = preference_keys

        return response
