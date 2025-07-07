from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request
from fastapi import HTTPException

from app.constants.enums.tenant_enums import TenantUserPlatformModes, TenantLoginMethods
from app.dependencies.auth_headers import auth_dependency
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.tenant.models.tenant_user import TenantUser
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.users.apis.update_user import UpdateUserRequestDto, UpdateUser
from app.services.users.models.user import User


# ========== Request and Response DTOs =========

class RequestUserDetailsDto(BaseSchema):
    name: str | None = None
    primary_mobile_number: str | None = None
    primary_mobile_number_country_code: str | None = None
    profile_picture_url: str | None = None
    location_id: int | None = None


class RequestEmploymentDetailsDto(BaseSchema):
    employment_entity_id: int | None = None
    reporting_manager_id: int | None = None
    country_id: int | None = None
    is_exclusive: bool | None = None


class RequestLoginDetailsDto(BaseSchema):
    method_name: TenantLoginMethods
    password: str | None = None
    send_password_link: bool | None = None


class UpdateTenantUserRequestDto(BaseSchema):
    id: int
    user_details: RequestUserDetailsDto | None = None
    employment_details: RequestEmploymentDetailsDto | None = None
    login_details: list[RequestLoginDetailsDto] | None = None
    platform_modes: list[TenantUserPlatformModes] | None = None


class UpdateTenantUserResponseDto(BaseSchema):
    success: bool
    message: str
    id: int


# ========== Logic Layer =========

class UpdateTenantUser(BaseApiHandler):
    def __init__(self, request_dto: UpdateTenantUserRequestDto, db_session: AsyncSession):
        self.request_dto = request_dto
        self.db_session = db_session
        self.tenant_user_repo = TenantUserRepository(self.db_session)

    async def execute(self) -> UpdateTenantUserResponseDto:
        tenant_user = await  self.__find_tenant_user()

        await self.__update_user_details(tenant_user.user)
        await self.__update_tenant_user_details(tenant_user)

        tenant_user = await self.tenant_user_repo.find_tenant_user_with_user(self.request_dto.id)

        update_params = self.__get_tenant_user_update_params()

        return UpdateTenantUserResponseDto(
            success=True,
            message="Tenant user updated successfully",
            id=tenant_user.id
        )

    async def __find_tenant_user(self) -> TenantUser:
        tenant_user = await self.tenant_user_repo.find_tenant_user_with_user(self.request_dto.id)
        if not tenant_user:
            raise ValueError("Tenant user not found")

        return tenant_user

    async def __update_user_details(self, user: User):
        if not self.request_dto.user_details:
            return

        update_params = self.request_dto.user_details.model_dump(exclude_none=True, exclude={"location_id"})
        update_params['id'] = user.id

        password_login_detail = next(
            (
                detail for detail in self.request_dto.login_details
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


# ========== API Router =========

router = APIRouter(dependencies=[Depends(auth_dependency)])


@router.put("/update_tenant_user", response_model=UpdateTenantUserResponseDto)
async def update_tenant_user(request: Request, request_dto: UpdateTenantUserRequestDto):
    db_session = request.state.db_session

    try:
        update_tenant_user_service = UpdateTenantUser(request_dto=request_dto, db_session=db_session)
        response = await update_tenant_user_service.execute()
        await db_session.commit()

        return response
    except ValueError as e:
        db_session.rollback()
        raise HTTPException(status_code=404, detail=str(e))
    except RuntimeError as e:
        db_session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        db_session.rollback()
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")
