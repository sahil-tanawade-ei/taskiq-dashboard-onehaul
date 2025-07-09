from fastapi import HTTPException, Query
from starlette.requests import Request

from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.validate_user import ValidateUser
from app.services.auth.schemas.validate_user import ValidateUserRequest, ValidateUserResponse

# ========= Api Endpoint =========

router = AuthApiRouter()


@router.get("/validate_user", response_model=ValidateUserResponse)
async def validate_user(request: Request, email: str = Query()):
    try:
        db_session = request.state.db_session
        request = ValidateUserRequest.model_validate({"email": email})
        handler = ValidateUser(request=request, db_session=db_session)
        return await handler.execute()
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e!s}")
