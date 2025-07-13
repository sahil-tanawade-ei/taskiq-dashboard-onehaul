from starlette.requests import Request

from app.core.error_handler import AppNotFoundError, AppBusinessLogicError, AppError, AppValidationError
from app.services.tenant.commands.update_tenant_user import UpdateTenantUser
from app.services.tenant.schemas.update_tenant_user import (
    UpdateTenantUserRequestDto,
    UpdateTenantUserResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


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
        raise AppNotFoundError(str(e))
    except RuntimeError as e:
        db_session.rollback()
        raise AppBusinessLogicError(str(e))
    except Exception as e:
        db_session.rollback()
        raise AppError(f"An unexpected error occurred: {e!s}")

