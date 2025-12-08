from typing import Any

from app.extensions.base_schema import BaseSchema
from app.internal.clients.admin_service_client import AdminServiceClient
from app.services.auth.auth_api_router import AuthApiRouter

router = AuthApiRouter()


@router.post("/list_resource_roles")
async def list_resource_roles(request_dto: dict[str, Any]):
    admin_client = AdminServiceClient()
    return await admin_client.post("resources/list_resource_roles", data=request_dto)
