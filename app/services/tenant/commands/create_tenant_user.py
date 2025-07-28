import secrets
import string
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.extensions.base_command import BaseCommand
from app.services.tenant.commands.create_novu_subscriber import CreateNovuSubscriber
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.create_novu_subscriber import CreateNovuSubscriberRequest
from app.services.tenant.schemas.create_tenant_user import CreateTenantUserRequestDto
from app.services.tenant.schemas.tenant_user_schema import TenantUserCreate
from app.services.users.commands.create_user import CreateUser
from app.services.users.schemas.create_user import CreateUserRequest
from app.utils.novu_helper import get_novu_subscriber_id


class CreateTenantUser(BaseCommand):
    def __init__(self, request: Request, request_dto: CreateTenantUserRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(self.db_session)
        self.current_tenant = request.state.current_tenant

    async def validate_request(self):
        if (self.request_dto.employment_details.is_exclusive and
                not self.request_dto.employment_details.exclusive_entity_id):
            raise AppValidationError(
                "Validation failed",
                details={"exclusive_entity_id": "Exclusive entity ID is required when resource type is exclusive."}
            )

    async def execute(self) -> dict[str, Any]:
        await super().execute()

        user_data = await self.__create_user()

        tenant_user = await self.__create_tenant_user(user_data["id"])
        novu_subscriber = await self.__create_novu_subscriber(user_data)

        return {"id": tenant_user.id, "subscriber_id": novu_subscriber["subscriber_id"]}

    async def __create_user(self) -> Any:
        user_data = self.request_dto.user_details.to_dict()

        user_create_data = {
            "name": user_data["name"], "email": user_data["email"],
            "primary_mobile_number": user_data.get("primary_mobile_number"),
            "primary_mobile_country_code": user_data.get("primary_mobile_country_code"),
            "alternate_mobile_number": user_data.get("alternate_mobile_number"),
            "alternate_mobile_country_code": user_data.get("alternate_mobile_country_code"),
            "password": self.__get_user_password()
        }

        create_request_dto = CreateUserRequest.model_validate(user_create_data)

        user_data = await CreateUser(self.db_session, create_request_dto).execute()

        return user_data
    
    async def __create_novu_subscriber(self, user_data: dict[str, Any]) -> Any:
        subscriber_info = {
            "subscriber_id": get_novu_subscriber_id(self.current_tenant.oh_tenant_id, user_data['reference_id']),
            "first_name": user_data["name"],
            "email": user_data["email"],
            "phone": f"{user_data['primary_mobile_country_code']}{user_data['primary_mobile_number']}"
        }

        create_novu_subscriber_dto = CreateNovuSubscriberRequest(**subscriber_info)

        response = await CreateNovuSubscriber(request_dto=create_novu_subscriber_dto).execute()

        return response.data

    def __get_user_password(self) -> str:
        login_details = self.request_dto.login_details

        email_login_detail = next(
            (x for x in login_details if x.method_name == "email" and x.password is not None),
            None
        )

        if email_login_detail and email_login_detail.password is not None:
            return email_login_detail.password
        else:
            characters = string.ascii_letters + string.digits
            return ''.join(secrets.choice(characters) for _ in range(12))

    async def __create_tenant_user(self, user_id: int) -> Any:
        employment_detail = self.request_dto.employment_details

        tenant_user_create = {
            "user_id": user_id,
            "tenant_id": self.current_tenant.id,
            "employment_entity_id": employment_detail.employment_entity_id,
            "is_exclusive": employment_detail.is_exclusive,
            "exclusive_entity_id": employment_detail.exclusive_entity_id,
            "onboarding_state": "pending",
            "allowed_login_methods": [login.method_name for login in self.request_dto.login_details],
            "allowed_platform_modes": [mode for mode in self.request_dto.platform_modes],
            "reporting_manager_id": employment_detail.reporting_manager_id,
        }

        tenant_user_create_dto = TenantUserCreate.model_validate(tenant_user_create)

        return await self.tenant_user_repo.create_tenant_user(tenant_user_create_dto)
