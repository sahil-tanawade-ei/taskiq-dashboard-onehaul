from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.jwt_auth import JwtAuthToken
from app.extensions.base_command import BaseCommand
from app.extensions.base_schema import BaseSchema


class GenerateAuthTokenRequest(BaseSchema):
    user_id: int
    user_session_id: int
    verify_totp: bool = False


class GenerateAuthToken(BaseCommand):
    def __init__(self, request: GenerateAuthTokenRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session

    def execute(self) -> dict[str, Any]:
        serialize_data = self.request.to_dict()
        token = JwtAuthToken.create_access_token(serialize_data)

        return {
            "success": True,
            "token": token,
            "user_id": self.request.user_id
        }
