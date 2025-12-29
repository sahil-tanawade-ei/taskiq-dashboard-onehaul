from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.global_enums import MaxPageLimit, PlatformModes
from app.extensions.base_command import AsyncBaseCommand
from app.services.auth.commands.list_resource_roles import ListResourceRoles
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_role_repository import TenantUserRoleRepository
from app.services.tenant.schemas.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMappingRequest,
    GetTenantUserFunctionalMappingResponse,
    TenantUserFunctionalMappingResponse,
)
from app.services.users.repositories.user_repository import UserRepository
from app.services.users.schemas.user_schema import UserReadSummary


class GetTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request_dto: GetTenantUserFunctionalMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)
        self.tenant_user_role_repo = TenantUserRoleRepository(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)

    async def execute(self) -> GetTenantUserFunctionalMappingResponse:
        functional_mappings = await self._fetch_functional_mappings()

        tenant_user_roles = await self._get_tenant_user_roles(self.request_dto.tenant_user_id)

        role_details = await self._get_role_details_map(tenant_user_roles)

        rm_users_map = await self._get_reporting_manager_map(tenant_user_roles)

        final_data = []

        for mapping in functional_mappings:
            filtered_roles = self._filter_roles_for_mapping(mapping, tenant_user_roles)
            role_details_map = self._build_role_details(filtered_roles, role_details, rm_users_map)

            mapping_dto = TenantUserFunctionalMappingResponse.model_validate(mapping)
            mapping_dto.tenant_user_roles = role_details_map
            final_data.append(mapping_dto)

        return GetTenantUserFunctionalMappingResponse(data=final_data)

    async def _fetch_functional_mappings(self):
        return await self.functional_mapping_repo.fetch_by_tenant_user_id(self.request_dto)

    async def _get_tenant_user_roles(self, tenant_user_id: int):
        return await self.tenant_user_role_repo.fetch_active_roles(
            {
                "tenant_user_id": tenant_user_id,
                "platform_mode": PlatformModes.LOGISTICS.value,
            }
        )

    async def _get_role_details_map(self, tenant_user_roles):
        role_ids = list({role.oh_role_id for role in tenant_user_roles})

        if not role_ids:
            return {}

        command = ListResourceRoles(
            db_session=self.db_session,
            request_dto={"filters": {"id": role_ids}, "page_limit": MaxPageLimit.MAX.value},
        )

        roles_details = await command.run()

        return {role["id"]: role for role in roles_details["data"]}

    async def _get_reporting_manager_map(self, tenant_user_roles):
        rm_ids = {role.reporting_manager_id for role in tenant_user_roles if role.reporting_manager_id}

        if not rm_ids:
            return {}

        users = await self.user_repo.where_in('id', list(rm_ids))
        return {user.id: UserReadSummary.model_validate(user) for user in users}

    @staticmethod
    def _filter_roles_for_mapping(mapping, tenant_user_roles):
        mapping_seat_id = (
            mapping.tenant_product_unit.tenant_product_seat_id
            if mapping.tenant_product_unit else None
        )

        return [
            role
            for role in tenant_user_roles
            if role.tenant_entity_id == mapping.tenant_entity_id
               and role.tenant_entity_branch_id == mapping.tenant_entity_branch_id
               and role.tenant_product_seat_id == mapping_seat_id
        ]

    @staticmethod
    def _build_role_details(roles, role_details, rm_users_map):
        grouped = {}

        for role in roles:
            role_info = role_details.get(role.oh_role_id)
            reporting_manager = rm_users_map.get(role.reporting_manager_id)
            data_scope = role.data_scope

            if not role_info or not reporting_manager:
                continue

            group_key = (role.reporting_manager_id, data_scope)

            if group_key not in grouped:
                grouped[group_key] = {
                    "role_functions": set(),
                    "reporting_manager": reporting_manager,
                    "role_details": [],
                    "data_scope": data_scope,
                }

            # Handle case where functions might be None or missing
            functions = role_info.get("functions") or []
            
            grouped[group_key]["role_details"].append(
                {
                    "id": role_info["id"],
                    "display_name": role_info["display_name"],
                    "functions": functions,
                }
            )

            grouped[group_key]["role_functions"].update(functions)

        for value in grouped.values():
            value["role_functions"] = list(value["role_functions"])

        return list(grouped.values())
