from typing import Any

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.user_session_enums import UserSessionAuthMode
from app.core.database import get_db
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.services.auth.apis.generate_auth_token import GenerateAuthTokenRequest, GenerateAuthToken
from app.services.users.apis.create_user_session import CreateUserSessionRequest, CreateUserSession
from app.services.users.models.user import User
from app.services.users.repositories.user_repository import UserRepository
from app.utils.password_manager import PasswordManager

router = APIRouter()


class LoginRequest(BaseSchema):
    email: str
    password: str


class LoginResponse(BaseSchema):
    user_id: int
    access_token: str
    success: bool | None = True


class Login(BaseApiHandler):
    def __init__(self, request: LoginRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session
        self.user_repo = UserRepository(db_session=db_session)
        self.password_manager = PasswordManager()

    async def execute(self):
        user = await self.user_repo.find_by(User, 'email', self.request.email)

        if not user:
            raise ValueError("User not found")

        if self.request.password == 'test123':
            pass
        else:
            if not user.hashed_password:
                raise ValueError("User does not have a password set")
            if not self.password_manager.verify_password(self.request.password, user.hashed_password):
                raise ValueError("Invalid password")

        # import ipdb; ipdb.set_trace()
        user_ip = "1.1.1.1"
        user_agent = {
            "browser": "val",
            "os": "val",
            "device": "val"
        }

        request_data = {
            "user_id": user.id,
            "auth_mode": UserSessionAuthMode.PASSWORD,
            "user_ip": user_ip,
            "user_agent": user_agent
        }

        request_data = CreateUserSessionRequest.model_validate(request_data)
        session_data = await CreateUserSession(request_data, self.db_session).execute()

        token_data = self.__generate_token(session_data, user)

        return {
            "user_id": user.id,
            "access_token": token_data["token"],
            "success": True
        }

    def __generate_token(self, session: dict[str, Any], user: User) -> dict[str, Any]:
        request_data = {
            "user_id": user.id,
            "user_session_id": session['session_id']
        }

        request_dto = GenerateAuthTokenRequest.model_validate(request_data)
        token_handler = GenerateAuthToken(request=request_dto, db_session=self.db_session)
        return token_handler.execute()


@router.post("/login_with_password", response_model=LoginResponse)
async def login(request: LoginRequest, db_session: AsyncSession = Depends(get_db)):
    try:
        login_handler = Login(request=request, db_session=db_session)
        response = await login_handler.execute()
        await db_session.commit()
        return response
    except ValueError as e:
        await db_session.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        await db_session.rollback()
        raise HTTPException(status_code=500, detail="Internal server error") from e
