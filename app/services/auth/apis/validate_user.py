from fastapi import Query
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.validate_user import ValidateUser
from app.services.auth.schemas.validate_user import ValidateUserRequest, ValidateUserResponse

# ========= Api Endpoint =========

router = AuthApiRouter()


@router.get("/validate_user", response_model=ValidateUserResponse)
async def validate_user(fastapi_request: Request, email: str = Query()):
    try:
        db_session = fastapi_request.state.db_session
        request_dto = ValidateUserRequest.model_validate({"email": email})
        handler = ValidateUser(request=request_dto, db_session=db_session)
        return await handler.execute()
    except ValueError as e:
        raise AppValidationError(str(e))
    except Exception as e:
        raise AppValidationError(f"An unexpected error occurred: {e!s}")
