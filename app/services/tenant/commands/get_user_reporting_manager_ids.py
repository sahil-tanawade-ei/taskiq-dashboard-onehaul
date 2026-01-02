from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.tenant_enums import (
    TenantUserFunctionalMappingState,
    TenantUserRoleState,
)
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.schemas.get_user_reporting_manager_ids import (
    GetUserReportingManagerIdsRequest,
    GetUserReportingManagerIdsResponse,
)


class GetUserReportingManagerIds(AsyncBaseCommand):
    def __init__(self, request_dto: GetUserReportingManagerIdsRequest, db_session: AsyncSession):
        super().__init__(db_session, request_dto=request_dto, with_transaction=False)
        self.request_dto = request_dto
        self.db_session = db_session

    async def execute(self) -> GetUserReportingManagerIdsResponse:
        functional_mapping_query = select(TenantUserFunctionalMapping).where(
            TenantUserFunctionalMapping.id == self.request_dto.functional_mapping_id,
            TenantUserFunctionalMapping.state == TenantUserFunctionalMappingState.ACTIVE.value
        )
        functional_mapping_result = await self.db_session.execute(functional_mapping_query)
        functional_mapping = functional_mapping_result.scalar_one_or_none()

        if not functional_mapping:
            return GetUserReportingManagerIdsResponse(reporting_manager_ids=[])

        tenant_entity_id = functional_mapping.tenant_entity_id
        tenant_entity_branch_id = functional_mapping.tenant_entity_branch_id
        tenant_product_unit_id = functional_mapping.tenant_product_unit_id

        # Use a set to track visited user_ids to prevent infinite loops
        visited = set()
        result_ids = set()

        async def _recursive_get_managers(current_user_id: int):
            # If a user is already visited, stop
            if current_user_id in visited:
                return

            visited.add(current_user_id)

            # Get user roles with the matching criteria
            role_query = select(TenantUserRole).where(
                TenantUserRole.user_id == current_user_id,
                TenantUserRole.tenant_entity_id == tenant_entity_id,
                TenantUserRole.tenant_entity_branch_id == tenant_entity_branch_id,
                TenantUserRole.tenant_product_unit_id == tenant_product_unit_id,
                TenantUserRole.state == TenantUserRoleState.ACTIVE.value
            )
            roles_result = await self.db_session.execute(role_query)
            roles = roles_result.scalars().all()

            # Get reporting_manager_ids from all roles
            reporting_manager_ids = []
            for role in roles:
                if role.reporting_manager_id is not None:
                    # Base condition: if user_id == reporting_manager_id, stop
                    if role.reporting_manager_id == current_user_id:
                        continue
                    reporting_manager_ids.append(role.reporting_manager_id)
                    result_ids.add(role.reporting_manager_id)

            # Recursively process each reporting manager
            for rm_id in reporting_manager_ids:
                await _recursive_get_managers(rm_id)

        # First Call to the recursive function
        await _recursive_get_managers(self.request_dto.user_id)

        return GetUserReportingManagerIdsResponse(reporting_manager_ids=list(result_ids))

