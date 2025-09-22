from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.tenant.models.tenant_user_auth_settings import TenantUserAuthSetting
from app.services.tenant.repositories.tenant_preference_repository import TenantPreferenceRepository
from app.services.tenant.schemas.tenant_user_auth_setting_schema import (
    TenantUserAuthSettingCreate,
    TenantUserAuthSettingRead,
    TenantUserAuthSettingUpdate,
)
from app.utils.totp_helper import generate_totp_secret


class TenantUserAuthSettingRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantUserAuthSetting)
        self.totp_secret = None
        self.set_totp_secret_key = False

    async def create_auth_setting(
            self, create_dto: TenantUserAuthSettingCreate
    ) -> TenantUserAuthSettingRead:
        auth_setting = await self.find_or_initialized_by({"tenant_user_id": create_dto.tenant_user_id, })

        if not auth_setting.totp_secret:
            auth_setting.totp_secret = generate_totp_secret()

        try:
            auth_setting = await self.update(auth_setting, **create_dto.to_dict())

            await self.db_session.flush()

            response = TenantUserAuthSettingRead.model_validate(auth_setting)

            if self.set_totp_secret_key:
                await self.set_totp_secret(response, auth_setting.totp_secret)

            return response
        except Exception as e:
            raise Exception(f"Error creating auth_setting: {e!s}")

    async def update_auth_setting(self, update_dto: TenantUserAuthSettingUpdate
                                  ) -> TenantUserAuthSettingRead:
        auth_setting = await self.find_by_id(update_dto.id)

        if not auth_setting:
            raise Exception(f"auth_setting with id {update_dto.id} not found")

        try:
            auth_setting = await self.update(auth_setting, **update_dto.to_dict(exclude_unset=True, exclude={"id"}))
            response = TenantUserAuthSettingRead.model_validate(auth_setting)

            if self.set_totp_secret_key:
                await self.set_totp_secret(response, auth_setting.totp_secret)
            return response

        except Exception as e:
            raise Exception(f"Error updating auth_setting: {e!s}")

    async def is_tenant_totp_mandatory(self, tenant_id: int) -> bool:
        tenant_preference_repo = TenantPreferenceRepository(db_session=self.db_session)
        response = await tenant_preference_repo.find_multiples({"tenant_id": tenant_id})

        for preference in response:
            if preference.preference_type == "totp_implementation":
                if hasattr(preference, 'data') and isinstance(preference.data, dict):
                    return preference.data.get('is_mandatory', False)

        return False

    async def get_totp_secret(self, auth_setting: TenantUserAuthSettingRead) -> str | None:
        self.totp_secret = None
        await self.set_totp_secret(auth_setting)
        return self.totp_secret

    async def set_totp_secret(self, auth_setting: TenantUserAuthSettingRead, totp_secret: str | None = None) -> None:
        if self.totp_secret:
            return None

        if totp_secret:
            self.totp_secret = totp_secret
            return None

        auth_setting = await self.find_by_id(auth_setting.id)

        self.totp_secret = auth_setting.totp_secret
        return None

    async def reset_totp_flags_for_tenant(self, tenant_id: int) -> None:
        update_stmt = (
            update(TenantUserAuthSetting)
            .where(TenantUserAuthSetting.tenant_id == tenant_id)
            .values(
                is_totp_mandatory=False,
                is_totp_exempted=False
            )
        )

        await self.db_session.execute(update_stmt)
        await self.db_session.flush()
