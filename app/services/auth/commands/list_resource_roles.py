from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.internal.clients.admin_service_client import AdminServiceClient


class ListResourceRoles(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: dict[str, Any]):
        super().__init__(db_session=db_session, request_dto=request_dto, with_transaction=False)

    async def execute(self):
        admin_client = AdminServiceClient()
        return await admin_client.post("resources/list_resource_roles", data=self.request_dto)
