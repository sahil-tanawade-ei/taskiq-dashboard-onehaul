from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import TenantLoginMethods
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import BaseCommand
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.update_tenant_user import (
    UpdateTenantUserRequestDto,
    UpdateTenantUserResponseDto,
)
from app.services.users.commands.update_user import UpdateUser, UpdateUserRequestDto
from app.services.users.models.user import User
from app.services.users.repositories.user_session_repository import UserSessionRepository


class UpdateTenantUser(BaseCommand):
    def __init__(self, request_dto: UpdateTenantUserRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(self.db_session)
        self.user_session_repo = UserSessionRepository(self.db_session)

    async def execute(self) -> UpdateTenantUserResponseDto:
        tenant_user = await  self.__find_tenant_user()

        await self.__update_user_details(tenant_user.user)
        await self.__update_tenant_user_details(tenant_user)

        tenant_user = await self.tenant_user_repo.find_tenant_user_with_user(self.request_dto.id)

        await self._remove_cached_sessions(user=tenant_user.user)

        return UpdateTenantUserResponseDto(
            success=True,
            message="Tenant user updated successfully",
            id=tenant_user.id
        )

    async def __find_tenant_user(self) -> TenantUser:
        tenant_user = await self.tenant_user_repo.find_tenant_user_with_user(self.request_dto.id)
        if not tenant_user:
            raise AppNotFoundError("Tenant user not found")

        return tenant_user

    async def __update_user_details(self, user: User):
        if not self.request_dto.user_details:
            return

        update_params = self.request_dto.user_details.model_dump(exclude_none=True, exclude={"location_id"})
        update_params['id'] = user.id

        password_login_detail = next(
            (
                detail for detail in (self.request_dto.login_details or [])
                if detail.method_name == TenantLoginMethods.PASSWORD
            ),
            None
        )

        if password_login_detail:
            if password_login_detail.send_password_link:
                pass  # todo Logic to send password reset link
            else:
                update_params["password"] = password_login_detail.password

        update_request_dto = UpdateUserRequestDto.model_validate(update_params)

        await UpdateUser(request_dto=update_request_dto, db_session=self.db_session).execute()

        return

    async def __update_tenant_user_details(self, tenant_user: TenantUser):
        update_params = self.__get_tenant_user_update_params()

        await self.tenant_user_repo.update(tenant_user, **update_params)

        return

    def __get_tenant_user_update_params(self) -> dict:
        if self.request_dto.employment_details is not None:
            update_params = self.request_dto.employment_details.model_dump(exclude_none=True)
        else:
            update_params = {}

        if self.request_dto.platform_modes:
            update_params["allowed_platform_modes"] = [
                mode.value for mode in self.request_dto.platform_modes
            ]

        if self.request_dto.login_details:
            update_params["allowed_login_methods"] = [
                detail.method_name.value for detail in self.request_dto.login_details
            ]

        return update_params

    async def _remove_cached_sessions(self, user: User) -> None:
        active_user_sessions = await self.user_session_repo.find_active_sessions_by_user(user)

        for session in active_user_sessions:
            await self.user_session_repo.invalidate_user_session_cache(session)
