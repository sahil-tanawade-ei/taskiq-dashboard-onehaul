from app.services.organization.commands.get_organization_persona import GetOrganizationPersona
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.organization_enums import OrganizationStakeholderType
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization import Organization
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.list_organization_personas import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationPersonasRequestDto,
    ListOrganizationPersonasResponseDto,
)
from app.services.organization.schemas.organization_persona import OrganizationPersonaReadSummary


class ListOrganizationPersonas(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationPersonasRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.tenant_entity_id = tenant_entity_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> ListOrganizationPersonasResponseDto:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = select(OrganizationPersona).where(OrganizationPersona.tenant_entity_id == self.tenant_entity_id)
        query = query.options(
            selectinload(OrganizationPersona.organization).selectinload(Organization.country),
            selectinload(OrganizationPersona.tenant_entity),
            selectinload(OrganizationPersona.organization_users).selectinload(OrganizationUser.user),
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(OrganizationStakeholder.stakeholder)
        )

        query = self.organization_persona_repo.apply_direct_filter(
            query, filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.organization_persona_repo.apply_indirect_filter(
            query, filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.organization_persona_repo.find_total_count_by_query(query)

        query = query.offset((page - 1) * page_limit).limit(page_limit)
        query = self.organization_persona_repo.apply_sorting(query, sort_by, sort_order)

        organization_personas = await self.organization_persona_repo.execute_query(query=query)

        data = []
        for op in organization_personas:
            persona_data = {
                "id": op.id,
                "persona_type": op.persona_type,
                "business_name": op.business_name,
                "business_type": op.business_type,
                "blocked_reason": op.blocked_reason,
                "organization_id": op.organization_id,
                "state": op.state,
                "kyc_state": op.kyc_state,
                "activation_state": op.activation_state,
                "display_id": op.display_id,
                "created_at": op.created_at,
                "updated_at": op.updated_at,
            }

            if op.organization:
                persona_data["organization"] = {
                    "id": op.organization.id,
                    "legal_name": op.organization.legal_name,
                    "trade_name": op.organization.trade_name,
                    "tax_number": op.organization.tax_number,
                    "country_details": None,
                }
                if op.organization.country:
                    persona_data["organization"]["country_details"] = {
                        "id": op.organization.country.id,
                        "name": op.organization.country.name,
                        "code": op.organization.country.country_code,
                    }
            
            # if op.tenant_entity:
            #     persona_data["tenant_entity"] = {
            #         "id": op.tenant_entity.id,
            #         "legal_name": op.tenant_entity.legal_name,
            #         "short_name": op.tenant_entity.short_name,
            #     }

            # if op.organization_users:
            #     persona_data["organization_users"] = [
            #         {
            #             "id": ou.id,
            #             "user": {
            #                 "id": ou.user.id,
            #                 "name": ou.user.name,
            #                 "email": ou.user.email,
            #                 "primary_mobile_number": ou.user.primary_mobile_number,
            #                 "primary_mobile_country_code": ou.user.primary_mobile_country_code,
            #             },
            #             "state": ou.state,
            #         }
            #         for ou in op.organization_users
            #     ]

            if op.organization_stakeholders:
                persona_data["organization_stakeholders"] = [
                    {
                        "id": os.id,
                        "organization_persona_id": os.organization_persona_id,
                        "organization_user_id": os.organization_user_id,
                        "mapped_to": os.mapped_to,
                        "stakeholder_id": os.stakeholder_id,
                        "stakeholder": {
                            "id": os.stakeholder.id,
                            "name": os.stakeholder.name,
                            "email": os.stakeholder.email,
                            "primary_mobile_number": os.stakeholder.primary_mobile_number,
                            "primary_mobile_country_code": os.stakeholder.primary_mobile_country_code,
                        },  
                        "state": os.state,
                        "stakeholder_type": os.stakeholder_type,
                        "stakeholder_rm_ids": os.stakeholder_rm_ids,
                        "functional_mapping_id": os.functional_mapping_id,
                        "service_type": os.service_type,
                    }
                    for os in op.organization_stakeholders
                ]       
                
                # Get sales agent stakeholder
                sales_agent_stakeholder = next(
                    (os for os in op.organization_stakeholders 
                     if os.stakeholder_type == OrganizationStakeholderType.SALES_AGENT.value),
                    None
                )

                if sales_agent_stakeholder and sales_agent_stakeholder.stakeholder:
                    persona_data["account_owner"] = sales_agent_stakeholder.stakeholder.name
                else:
                    persona_data["account_owner"] = None

            data.append(OrganizationPersonaReadSummary.model_validate(persona_data))

        from app.services.organization.schemas.get_organization_persona import GetOrganizationPersonaRequestDto
        request_dto = GetOrganizationPersonaRequestDto(organization_persona_id=5, tenant_entity_id=1)
        await GetOrganizationPersona.kiq(queue="critical", task_name="get_organization_persona", request_data=request_dto.to_dict())

        return ListOrganizationPersonasResponseDto(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

