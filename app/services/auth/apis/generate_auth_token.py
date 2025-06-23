from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import Platform
from app.core.jwt_auth import JwtAuthToken
from app.extensions.base_api_handler import BaseApiHandler
from app.extensions.base_schema import BaseSchema
from app.utils.serialization import serialize_dict_with_enums


class GenerateAuthTokenRequest(BaseSchema):
    user_id: int
    user_session_id: int
    platform: Platform


class GenerateAuthToken(BaseApiHandler):
    def __init__(self, request: GenerateAuthTokenRequest, db_session: AsyncSession):
        self.request = request
        self.db_session = db_session

    def execute(self) -> dict[str, Any]:
        serialize_data = serialize_dict_with_enums(self.request.model_dump())
        token = JwtAuthToken.create_access_token(serialize_data)

        return {
            "success": True,
            "token": token,
            "user_id": self.request.user_id
        }
