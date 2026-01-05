import array
from typing import Any


from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import (
    TenantUserFunctionalMappingState,
    TenantUserRoleState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.schemas.get_tenant_user_reporting_manager_ids import (
    GetTenantUserReportingManagerIdsRequest,
    GetTenantUserReportingManagerIdsResponse,
)


class GetTenantUserReportingManagerIds(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantUserReportingManagerIdsRequest, db_session: AsyncSession):
        super().__init__(db_session, request_dto=request_dto, with_transaction=False)
        self.request_dto = request_dto
        self.db_session = db_session

    async def execute(self) -> GetTenantUserReportingManagerIdsResponse:
        functional_mapping_query = select(TenantUserFunctionalMapping).where(
            TenantUserFunctionalMapping.id == self.request_dto.functional_mapping_id,
            TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value
        )
        functional_mapping_result = await self.db_session.execute(functional_mapping_query)
        functional_mapping = functional_mapping_result.scalar_one_or_none()

        if not functional_mapping:
            return GetTenantUserReportingManagerIdsResponse(reporting_manager_ids=[])

        tenant_entity_id = functional_mapping.tenant_entity_id
        tenant_entity_branch_id = functional_mapping.tenant_entity_branch_id
        tenant_product_unit_id = functional_mapping.tenant_product_unit_id

        role_query = select(TenantUserRole).where(
            TenantUserRole.tenant_entity_id == tenant_entity_id,
            TenantUserRole.tenant_entity_branch_id == tenant_entity_branch_id,
            TenantUserRole.tenant_product_unit_id == tenant_product_unit_id,
            TenantUserRole.state == TenantUserRoleState.ACTIVE.value,
            TenantUserRole.role_function == self.request_dto.role_function
        )

        roles_result = await self.db_session.execute(role_query)
        roles_objects = roles_result.scalars().all()

        roles = [
            {
                "user_id": role.user_id,
                "reporting_manager_id": role.reporting_manager_id,
            }
            for role in roles_objects
        ]

        async def _recursive_get_managers(current_user_id: int, roles: list[dict]):
            current_user_roles = [role for role in roles if role["user_id"] == current_user_id]

            if not current_user_roles:
                return []

            current_user_role = current_user_roles[0]
            reporting_manager_id = current_user_role.get("reporting_manager_id")

            if not reporting_manager_id or reporting_manager_id == current_user_id:
                return []
            else:
                rm_ids = await _recursive_get_managers(reporting_manager_id, roles)
                return [reporting_manager_id] + (rm_ids if rm_ids else [])

        # First Call to the recursive function
        reporting_manager_ids = await _recursive_get_managers(self.request_dto.user_id, roles)

        reporting_manager_ids = list(set(reporting_manager_ids))

        return GetTenantUserReportingManagerIdsResponse(reporting_manager_ids=reporting_manager_ids)
