from sqlalchemy import and_, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.oh_admin_enums import ResourceFunction
from app.constants.enums.organization_enums import OrganizationStakeholderType
from app.constants.enums.tenant_enums import TenantUserRoleState
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.repositories.organization_stakeholder_repository import (
    OrganizationStakeholderRepository,
)
from app.services.organization.schemas.list_organization_stakeholders import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationStakeholdersRequestDto,
    ListOrganizationStakeholdersResponseDto,
)
from app.services.organization.schemas.organization_stakeholder import (
    OrganizationStakeholderReadSummary,
)
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.models.tenant_user_role import TenantUserRole
from app.services.users.models.user import User


class ListOrganizationStakeholders(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationStakeholdersRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.stakeholder_repo = OrganizationStakeholderRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id

    async def execute(self) -> ListOrganizationStakeholdersResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        organization_persona_id = self.request_dto.organization_persona_id

        persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(
            organization_persona_id=organization_persona_id,
            tenant_entity_id=self.tenant_entity_id
        )
        if not persona:
            raise AppNotFoundError(f"Organization persona with id {organization_persona_id} not found")

        query = select(OrganizationStakeholder).where(
            OrganizationStakeholder.organization_persona_id == organization_persona_id
        ).options(
            selectinload(OrganizationStakeholder.stakeholder),
            selectinload(OrganizationStakeholder.organization_user).selectinload(
                OrganizationUser.user
            ),
            selectinload(OrganizationStakeholder.functional_mapping).selectinload(
                TenantUserFunctionalMapping.tenant_entity_branch
            ),
            selectinload(OrganizationStakeholder.functional_mapping).selectinload(
                TenantUserFunctionalMapping.tenant_product_unit
            ),
        )

        query = self.stakeholder_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.stakeholder_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.stakeholder_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)

        query = self.stakeholder_repo.apply_sorting(query, sort_by, sort_order)

        result = await self.db_session.execute(query)
        stakeholders = result.scalars().all()

        functional_mapping_ids = [
            os.functional_mapping_id 
            for os in stakeholders 
            if os.functional_mapping_id
        ]

        # Get reporting managers for all functional mappings
        reporting_managers_map = await self._get_reporting_managers(functional_mapping_ids)

        stakeholders_data = []
        for os in stakeholders:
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
            }
            stakeholders_data.append(OrganizationStakeholderReadSummary.model_validate(stakeholder_data))

        return ListOrganizationStakeholdersResponseDto(
            data=stakeholders_data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit
        )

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

