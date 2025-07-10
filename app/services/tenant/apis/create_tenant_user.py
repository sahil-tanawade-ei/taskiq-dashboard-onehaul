from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from starlette.requests import Request

from app.services.tenant.commands.create_tenant_user import CreateTenantUser
from app.services.tenant.schemas.create_tenant_user import (
    CreateTenantUserRequestDto,
    CreateTenantUserResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/create_tenant_user", response_model=CreateTenantUserResponseDto)
async def create_tenant_user(request: Request, request_dto: CreateTenantUserRequestDto):
    db_session = request.state.db_session

    try:
        command = CreateTenantUser(request_dto=request_dto, db_session=db_session)

        command_response = await command.execute()

        response = CreateTenantUserResponseDto(
            success=True,
            message="Tenant user created successfully",
            tenant_user_id=command_response["id"]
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
