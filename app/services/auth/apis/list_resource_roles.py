from typing import Any

from starlette.requests import Request

from app.services.auth.auth_api_router import AuthApiRouter
from app.services.auth.commands.list_resource_roles import ListResourceRoles

router = AuthApiRouter()


@router.post("/list_resource_roles", response_model=dict[str, Any])
async def list_resource_roles(request: Request, request_dto: dict[str, Any]):
    db_session = request.state.db_session
    command = ListResourceRoles(request_dto=request_dto, db_session=db_session)
    return await command.run()
