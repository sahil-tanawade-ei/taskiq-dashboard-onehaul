from app.services.organization.models import organization_user
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.get_organization_stakeholders import (
    GetOrganizationStakeholdersResponseDto,
)
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderReadSummary
from app.services.tenant.schemas.tenant_user_functional_mapping import TenantUserFunctionalMappingRead
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user import TenantUser
from app.services.users.models.user import User
from app.constants.enums.tenant_enums import TenantUserRoleState, TenantUserState
from sqlalchemy import func, and_, or_
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.constants.enums.organization_enums import OrganizationStakeholderType
from app.constants.enums.oh_admin_enums import ResourceFunction


# Only made for Sales Agent now, will change later it to list api with filtering by stakeholder type
class GetOrganizationStakeholders(AsyncBaseCommand):
    def __init__(self, organization_persona_id: int, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session, False)
        self.organization_persona_id = organization_persona_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> GetOrganizationStakeholdersResponseDto:
        query = select(OrganizationPersona).where(
            OrganizationPersona.id == self.organization_persona_id,
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id
        ).options(
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(
                OrganizationStakeholder.stakeholder
            ),
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(
                OrganizationStakeholder.organization_user
            ).selectinload(
                OrganizationUser.user
            ),
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(
                OrganizationStakeholder.functional_mapping
            ).selectinload(
                TenantUserFunctionalMapping.tenant_entity_branch
            ),
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(
                OrganizationStakeholder.functional_mapping
            ).selectinload(
                TenantUserFunctionalMapping.tenant_product_unit
            ),
        )

        result = await self.db_session.execute(query)
        op = result.scalar_one_or_none()

        if not op:
            raise AppNotFoundError(f"Organization persona with id {self.organization_persona_id} not found")

        stakeholders = []
        # Filter only stakeholders with type "sales_agent"
        filtered_stakeholders = [
            os for os in (op.organization_stakeholders or [])
            if os.stakeholder_type == OrganizationStakeholderType.SALES_AGENT.value
        ]

        if filtered_stakeholders:
            # Collect all functional mapping IDs to query reporting managers
            functional_mapping_ids = [
                os.functional_mapping_id 
                for os in filtered_stakeholders 
                if os.functional_mapping_id
            ]

            # Get reporting managers for all functional mappings
            reporting_managers_map = await self._get_reporting_managers(functional_mapping_ids)

            for os in filtered_stakeholders:
                functional_mapping = os.functional_mapping
                reporting_managers = reporting_managers_map.get(os.functional_mapping_id, []) if os.functional_mapping_id else []

                stakeholder_data = {
                    "id": os.id,
                    "stakeholder_id": os.stakeholder_id,
                    "organization_persona_id": os.organization_persona_id,
                    "organization_user_id": os.organization_user_id,
                    "mapped_to": os.mapped_to,
                    "stakeholder": {
                        "id": os.stakeholder.id,
                        "name": os.stakeholder.name,
                        "email": os.stakeholder.email,
                        "primary_mobile_number": os.stakeholder.primary_mobile_number,
                        "primary_mobile_country_code": os.stakeholder.primary_mobile_country_code,
                        "alternate_mobile_number": os.stakeholder.alternate_mobile_number,
                        "alternate_mobile_country_code": os.stakeholder.alternate_mobile_country_code,
                    },
                    "organization_user": {
                        "id": os.organization_user.user.id,
                        "name": os.organization_user.user.name,
                        "email": os.organization_user.user.email,
                        "primary_mobile_number": os.organization_user.user.primary_mobile_number,
                        "primary_mobile_country_code": os.organization_user.user.primary_mobile_country_code,
                        "alternate_mobile_number": os.organization_user.user.alternate_mobile_number,
                        "alternate_mobile_country_code": os.organization_user.user.alternate_mobile_country_code
                    } if os.organization_user else None,
                    "state": os.state,
                    "stakeholder_type": os.stakeholder_type,
                    "stakeholder_rm_ids": os.stakeholder_rm_ids,
                    "functional_mapping_id": os.functional_mapping_id,
                    "functional_mapping": {
                        "id": functional_mapping.id,
                        "state": functional_mapping.state,
                        "tenant_entity_id": functional_mapping.tenant_entity_id,
                        "tenant_user_id": functional_mapping.tenant_user_id,
                        "tenant_id": functional_mapping.tenant_id,
                        "platform_mode": functional_mapping.platform_mode,
                        "tenant_entity_branch_id": functional_mapping.tenant_entity_branch_id,
                        "tenant_product_unit_id": functional_mapping.tenant_product_unit_id,
                        "tenant_entity_branch": {
                            "id": functional_mapping.tenant_entity_branch.id,
                            "name": functional_mapping.tenant_entity_branch.name,
                        } if functional_mapping.tenant_entity_branch else None,
                        "tenant_product_unit": {
                            "id": functional_mapping.tenant_product_unit.id,
                            "name": functional_mapping.tenant_product_unit.name,
                        } if functional_mapping.tenant_product_unit else None,
                        "reporting_managers": reporting_managers,
                    } if functional_mapping else None,
                    "service_type": os.service_type,
                    "created_at": os.created_at,
                    "state": os.state,
                }
                stakeholders.append(OrganizationStakeholderReadSummary.model_validate(stakeholder_data))

        return GetOrganizationStakeholdersResponseDto(data=stakeholders)

    async def _get_reporting_managers(self, functional_mapping_ids: list[int]) -> dict[int, list[dict]]:
        """Get reporting managers for functional mappings."""
        if not functional_mapping_ids:
            return {}

        join_condition = and_(
            TenantUserRole.tenant_user_id == TenantUserFunctionalMapping.tenant_user_id,
            TenantUserRole.tenant_entity_id == TenantUserFunctionalMapping.tenant_entity_id,
            or_(
                TenantUserRole.tenant_entity_branch_id == TenantUserFunctionalMapping.tenant_entity_branch_id,
                and_(
                    TenantUserRole.tenant_entity_branch_id.is_(None),
                    TenantUserFunctionalMapping.tenant_entity_branch_id.is_(None),
                ),
            ),
            or_(
                TenantUserRole.tenant_product_unit_id == TenantUserFunctionalMapping.tenant_product_unit_id,
                and_(
                    TenantUserRole.tenant_product_unit_id.is_(None),
                    TenantUserFunctionalMapping.tenant_product_unit_id.is_(None),
                ),
            ),
        )

        reporting_manager_query = (
            select(
                TenantUserFunctionalMapping.id,
                func.array_agg(func.distinct(TenantUserRole.reporting_manager_id)).label("reporting_manager_ids")
            )
            .join(TenantUserRole, join_condition)
            .where(
                TenantUserFunctionalMapping.id.in_(functional_mapping_ids),
                TenantUserRole.state == TenantUserRoleState.ACTIVE.value,
                TenantUserRole.reporting_manager_id.is_not(None),
                TenantUserRole.role_function == ResourceFunction.SALES.value
            )
            .group_by(TenantUserFunctionalMapping.id)
        )

        result = await self.db_session.execute(reporting_manager_query)
        role_results = result.all()
        
        reporting_manager_user_ids = set()
        functional_mapping_to_rm_ids = {}
        
        for row in role_results:
            functional_mapping_id = row[0]
            rm_ids = row[1] if row[1] is not None else []
            rm_ids = [rm_id for rm_id in rm_ids if rm_id is not None]
            functional_mapping_to_rm_ids[functional_mapping_id] = rm_ids
            reporting_manager_user_ids.update(rm_ids)
        
        users_map = {}
        if reporting_manager_user_ids:
            users_query = select(User).where(User.id.in_(reporting_manager_user_ids))
            users_result = await self.db_session.execute(users_query)
            users = users_result.scalars().all()
            users_map = {user.id: user for user in users}
        
        result_map = {}
        for functional_mapping_id, rm_ids in functional_mapping_to_rm_ids.items():
            reporting_managers = []
            for rm_id in rm_ids:
                if rm_id in users_map:
                    user = users_map[rm_id]
                    reporting_managers.append({
                        "id": user.id,
                        "name": user.name,
                        "email": user.email,
                    })
            result_map[functional_mapping_id] = reporting_managers
        
        return result_map

