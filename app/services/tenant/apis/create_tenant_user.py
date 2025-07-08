import secrets
import string
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import EmailStr
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.tenant_enums import TenantLoginMethods, TenantUserPlatformModes
from app.dependencies.auth_headers import auth_dependency
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.tenant_user_schema import TenantUserCreate
from app.services.users.apis.create_user import CreateUser, CreateUserRequest


# ========== Request and Response DTOs =========
class RequestUserDetailsDto(BaseSchema):
    name: str
    email: EmailStr
    primary_mobile_number: str | None = None
    primary_mobile_country_code: str | None = None
    secondary_mobile_number: str | None = None
    profile_picture_url: str | None = None
    location_id: int | None = None


class RequestEmploymentDetailsDto(BaseSchema):
    employment_entity_id: int
    reporting_manager_id: int | None = None
    country_id: int | None = None
    is_exclusive: bool = False
    exclusive_entity_id: int | None = None


class RequestLoginDetailsDto(BaseSchema):
    method_name: TenantLoginMethods
    password: str | None = None
    send_password_link: bool = False


class CreateTenantUserRequestDto(BaseSchema):
    user_details: RequestUserDetailsDto
    employment_details: RequestEmploymentDetailsDto
    login_details: list[RequestLoginDetailsDto]
    platform_modes: list[TenantUserPlatformModes]
    onboarding_method: str = "direct"
    send_email_notification: bool = False


class CreateTenantUserResponseDto(BaseSchema):
    success: bool
    message: str
    tenant_user_id: int


# ========== Logic Layer =========

class CreateTenantUser(BaseApiHandler):
    def __init__(self, request_dto: CreateTenantUserRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    def validate_request(self):
        if (self.request_dto.employment_details.is_exclusive and
                not self.request_dto.employment_details.exclusive_entity_id):
            raise ValueError("Exclusive entity ID is required when resource type is exclusive.")

    async def execute(self) -> dict[str, Any]:
        super().execute()
        user_data = await self.__create_user()
        tenant_user = await self.__create_tenant_user(user_data["id"])

        return {"id": tenant_user.id}

    async def __create_user(self) -> Any:
        user_data = self.request_dto.user_details.model_dump()

        user_create_data = {
            "name": user_data["name"], "email": user_data["email"],
            "primary_mobile_number": user_data.get("primary_mobile_number"),
            "primary_mobile_country_code": user_data.get("primary_mobile_country_code"),
            "password": self.__get_user_password()
        }

        create_request_dto = CreateUserRequest.model_validate(user_create_data)

        user_data = await CreateUser(self.db_session, create_request_dto).execute()

        return user_data

    def __get_user_password(self) -> str:
        login_details = self.request_dto.login_details

        email_login_detail = next(
            (x for x in login_details if x.method_name == "email" and x.password is not None),
            None
        )

        if email_login_detail:
            return email_login_detail.password
        else:
            characters = string.ascii_letters + string.digits
            return ''.join(secrets.choice(characters) for _ in range(12))

    async def __create_tenant_user(self, user_id: int) -> Any:
        employment_detail = self.request_dto.employment_details

        tenant_user_create = {
            "user_id": user_id,
            "tenant_id": 8,
            "employment_entity_id": employment_detail.employment_entity_id,
            "is_exclusive": employment_detail.is_exclusive,
            "exclusive_entity_id": employment_detail.exclusive_entity_id,
            "onboarding_state": "pending",
            "allowed_login_methods": [login.method_name.value for login in self.request_dto.login_details],
            "allowed_platform_modes": [mode.value for mode in self.request_dto.platform_modes],
            "reporting_manager_id": employment_detail.reporting_manager_id,
        }

        tenant_user_create_dto = TenantUserCreate.model_validate(tenant_user_create)

        return await self.tenant_user_repo.create_tenant_user(tenant_user_create_dto)


# ========== API Router =========

router = APIRouter(dependencies=[Depends(auth_dependency)])


@router.post("/create_tenant_user", response_model=CreateTenantUserResponseDto)
async def create_tenant_user(request: Request, request_dto: CreateTenantUserRequestDto):
    db_session = request.state.db_session

    try:
        handler = CreateTenantUser(request_dto=request_dto, db_session=db_session)

        handler_response = await handler.execute()

        response = CreateTenantUserResponseDto(
            success=True,
            message="Tenant user created successfully",
            tenant_user_id=handler_response["id"]
        )

        await db_session.commit()

        return response

    except ValueError as e:
        await db_session.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except SQLAlchemyError as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
