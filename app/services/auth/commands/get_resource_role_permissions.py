import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis_cache import redis_cache
from app.extensions.base_command import AsyncBaseCommand
from app.internal.clients.admin_service_client import AdminServiceClient


class GetResourceRolePermissions(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: dict):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.role_id = request_dto.get("role_id")
        self.admin_client = AdminServiceClient()

    async def execute(self):
        cache_key = self._cached_key(self.role_id)

        cached = await redis_cache.get_without_namespace(cache_key)

        if cached:
            return json.loads(cached)

        response = await self.admin_client.get(
            path="resources/get_resource_role_permissions",
            params={"role_id": self.role_id},
        )

        return response

    @staticmethod
    def _cached_key(role_id: int) -> str:
        return f"admin:resource_role_permissions:{role_id}"
