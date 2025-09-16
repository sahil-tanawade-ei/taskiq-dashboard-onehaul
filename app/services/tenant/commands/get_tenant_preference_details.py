from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantLoginMethods
from app.constants.enums.tenant_preference_enums import TenantPreferenceState, TenantPreferenceType
from app.constants.enums.tenant_user_auth_setting_enums import TenantUserAuthSettingState
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_preference import TenantPreference
from app.services.tenant.models.tenant_user_auth_settings import TenantUserAuthSetting
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.schemas.get_tenant_preference_details import GetTenantPreferenceDetailsRequest, \
    GetTenantPreferenceDetailsResponse
from app.services.tenant.schemas.tenant_preference_schema import TenantPreferenceRead


class GetTenantPreferenceDetails(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantPreferenceDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_preference_repo = TenantPreferenceRepository(db_session=db_session)

    async def execute(self) -> GetTenantPreferenceDetailsResponse:
        tenant_id = self.request_dto.tenant_id

        query = select(TenantPreference).where(TenantPreference.tenant_id == tenant_id).where(
            TenantPreference.state == TenantPreferenceState.ACTIVE.value)

        if self.request_dto.preference_type:
            query = query.where(TenantPreference.preference_type == self.request_dto.preference_type)

        result = await self.db_session.execute(query)

        preference_data = result.scalars().all()

        query_auth_setting = (
            select(
                TenantUserAuthSetting.state,
                func.array_agg(TenantUserAuthSetting.tenant_user_id).label('tenant_user_ids')
            )
            .where(TenantUserAuthSetting.tenant_id == tenant_id)
            .where(
                or_(
                    TenantUserAuthSetting.is_totp_mandatory == True,
                    TenantUserAuthSetting.is_totp_exempted == True
                )
            )
            .where(TenantUserAuthSetting.state.in_([
                TenantUserAuthSettingState.ACTIVE.value,
                TenantUserAuthSettingState.INACTIVE.value
            ]))
            .group_by(TenantUserAuthSetting.state)
        )

        user_auth_setting = await self.db_session.execute(query_auth_setting)
        user_auth_settings_data = user_auth_setting.all()

        mandatory_totp_tenant_user_ids = []
        excluded_totp_tenant_user_ids = []

        for row in user_auth_settings_data:
            if row.state == TenantUserAuthSettingState.ACTIVE.value:
                mandatory_totp_tenant_user_ids = row.tenant_user_ids or []
            elif row.state == TenantUserAuthSettingState.INACTIVE.value:
                excluded_totp_tenant_user_ids = row.tenant_user_ids or []

        default_login_methods = None
        allowed_login_methods = None
        totp_implementation = None

        for preference in preference_data:
            preference_type_enum = TenantPreferenceType(preference.preference_type)
            preference_state_enum = TenantPreferenceState(preference.state)

            preference_read = TenantPreferenceRead(
                tenant_id=preference.tenant_id,
                preference_type=preference_type_enum,
                data=preference.data,
                state=preference_state_enum
            )

            if preference.preference_type == TenantPreferenceType.DEFAULT_LOGIN_METHODS.value:
                default_login_methods = preference_read
            elif preference.preference_type == TenantPreferenceType.ALLOWED_LOGIN_METHODS.value:
                allowed_login_methods = preference_read
            elif preference.preference_type == TenantPreferenceType.TOTP_IMPLEMENTATION.value:
                totp_implementation = preference_read

        response = GetTenantPreferenceDetailsResponse(
            default_login_methods=default_login_methods,
            allowed_login_methods=allowed_login_methods,
            totp_implementation=totp_implementation,
            mandatory_totp_tenant_user_ids=mandatory_totp_tenant_user_ids,
            excluded_totp_tenant_user_ids=excluded_totp_tenant_user_ids
        )
        response.preference_types = [e.value for e in TenantPreferenceType]
        response.login_methods = [e.value for e in TenantLoginMethods]
        return response
