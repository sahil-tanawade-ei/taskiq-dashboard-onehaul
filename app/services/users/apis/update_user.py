from fastapi import Request

from app.db.transaction import transaction
from app.services.users.commands.update_user import UpdateUser
from app.services.users.schemas.update_user import (
    UpdateUserRequestDto,
    UpdateUserResponseDto,
)
from app.services.users.user_api_router import UserApiRouter

router = UserApiRouter()


@router.put("/update_user", response_model=UpdateUserResponseDto)
async def update_user(request: Request, request_dto: UpdateUserRequestDto):
    db_session = request.state.db_session

    async with transaction(db_session):
        user_id = request.state.user_id

        request_dto.id = user_id
        result = await UpdateUser(request_dto=request_dto, db_session=db_session).execute()
        return UpdateUserResponseDto(**result)
