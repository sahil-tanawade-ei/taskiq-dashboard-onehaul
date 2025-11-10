from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import (
    TenantLoginMethods,
    TenantPreferenceState,
    TenantPreferenceType,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.helpers.tenant_helper import TenantHelper
from app.services.tenant.models.tenant_preference import TenantPreference
from app.services.tenant.models.tenant_user_auth_settings import TenantUserAuthSetting
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.schemas.get_tenant_preference_details import (
    GetTenantPreferenceDetailsRequest,
    GetTenantPreferenceDetailsResponse,
)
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
                TenantUserAuthSetting.is_totp_mandatory == True,
                TenantUserAuthSetting.is_totp_exempted == True,
                TenantUserAuthSetting.tenant_user_id
            )
            .where(TenantUserAuthSetting.tenant_id == tenant_id)
            .where(
                or_(
                    TenantUserAuthSetting.is_totp_mandatory == True,
                    TenantUserAuthSetting.is_totp_exempted == True
                )
            )
        )

        user_auth_setting = await self.db_session.execute(query_auth_setting)
        user_auth_settings_data = user_auth_setting.fetchall()

        mandatory_totp_tenant_user_ids = []
        excluded_totp_tenant_user_ids = []

        for row in user_auth_settings_data:
            if row[0]:
                mandatory_totp_tenant_user_ids.append(row[2])
            elif row[1]:
                excluded_totp_tenant_user_ids.append(row[2])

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

        tenant_totp_implementations = TenantHelper().serialize_totp_user_settings(totp_implementation,
                                                                                  mandatory_totp_tenant_user_ids,
                                                                                  excluded_totp_tenant_user_ids)

        response = GetTenantPreferenceDetailsResponse(
            default_login_methods=default_login_methods,
            allowed_login_methods=allowed_login_methods,
            totp_implementation=totp_implementation,
            mandatory_totp_tenant_user_ids=mandatory_totp_tenant_user_ids,
            excluded_totp_tenant_user_ids=excluded_totp_tenant_user_ids,
            tenant_totp_implementations=tenant_totp_implementations
        )

        response.preference_types = [e.value for e in TenantPreferenceType]

        response.login_methods = [e.value for e in TenantLoginMethods]

        return response
