from pydantic import ValidationError
from starlette.requests import Request

from app.services.auth.commands.logout import LogoutCommand
from app.services.auth.schemas.logout import LogoutRequest, LogoutResponse
from app.services.users.user_api_router import UserApiRouter
from app.core.error_handler import AppValidationError, AppError

router = UserApiRouter()


@router.post("/logout", response_model=LogoutResponse)
async def logout(request: Request) -> LogoutResponse:
    db_session = request.state.db_session

    try:
        user = request.state.session_data.get("user")
        dto_payload = {"user_id": user.id, "user_session_id": request.state.session_id}

        command_dto = LogoutRequest.model_validate(dto_payload)
        command = LogoutCommand(request_dto=command_dto, db_session=db_session)

        result = await command.execute()

        await db_session.commit()

        return LogoutResponse.model_validate(result)

    except ValidationError as exc:
        await db_session.rollback()
        raise AppValidationError(f"Validation error: {exc.errors()}") from exc

    except ValueError as exc:
        await db_session.rollback()
        raise AppValidationError(f"Validation error: {exc}") from exc

    except Exception as exc:
        await db_session.rollback()
        raise AppError(f"Unexpected logout error: {exc}") from exc
