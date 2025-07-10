from fastapi import Request

from app.services.users.commands.list_users import ListUsers
from app.services.users.schemas.list_users import ListUsersRequestDto, ListUsersResponseDto
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


@router.post("/list_users", response_model=ListUsersResponseDto)
async def list_tenant_users(request: Request, request_dto: ListUsersRequestDto):
    db_session = request.state.db_session
    return await ListUsers(request_dto, db_session).execute()
