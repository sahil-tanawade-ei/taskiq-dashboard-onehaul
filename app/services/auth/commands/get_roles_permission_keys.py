from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.internal.clients.admin_service_client import AdminServiceClient
from app.services.auth.schemas.get_roles_permission_keys import (
    GetRolesPermissionKeysRequest,
    GetRolesPermissionKeysResponse,
)


class GetRolesPermissionKeys(AsyncBaseCommand):
    def __init__(self, request_dto: GetRolesPermissionKeysRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, request_dto=request_dto)

    async def execute(self) -> GetRolesPermissionKeysResponse:
        filters = {
            "platform_mode": self.request_dto.platform_mode,
        }

        if self.request_dto.product_seat_ids:
            filters["resource_product_id"] = self.request_dto.product_seat_ids

        payload = {
            "filters": filters,
            "resource_role_id": self.request_dto.role_ids,
            "state": "active",
            "only_permission_keys_requested": True,
        }

        client = AdminServiceClient()

        response = await client.post(
            path="resources/list_resource_role_permissions",
            data=payload,
        )

        data = response.get("data", [])

        unique_permission_keys = {
            item["resource_feature_permission"]["id_key"]
            for item in data
        }

        return GetRolesPermissionKeysResponse.model_validate(
            {"permission_keys": list(unique_permission_keys)}
        )
