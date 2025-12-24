from app.services.tenant.models import tenant_entity
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization import Organization
from app.services.tenant.models.tenant_entity import TenantEntity
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_persona import OrganizationPersonaReadSummary
from app.services.organization.schemas.validate_organization_uniqueness import (
    ValidateOrganizationUniquenessRequestDto,
    ValidateOrganizationUniquenessResponseDto,
)
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.locations.models.tenant_location import TenantLocation
from app.constants.enums.organization_enums import OrganizationAction
from app.services.tenant.schemas.tenant_entity import TenantEntityReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary


class ValidateOrganizationUniqueness(AsyncBaseCommand):
    """
    Validations (in order):
    1) Organization uniqueness (tax_number + country_id) -> HTTP 200 response (organisation will be linked to the Entity)
    2) Persona already exists for org + persona_type -> HTTP 200 response (will be linked to the Entity)
    3) Customer entity existence (OrganizationPersona with tenant_entity_id) -> HTTP 200 response (will be linked to the Entity)
    4) Organization user association (added_by_user already tagged on same customer entity) -> HTTP 200 response (user will be tagged)
    """

    def __init__(
        self,
        request_dto: ValidateOrganizationUniquenessRequestDto,
        current_user_id: int,
        tenant_entity_id: int,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.current_user_id = current_user_id
        self.tenant_entity_id = tenant_entity_id

    async def execute(self) -> ValidateOrganizationUniquenessResponseDto:
        # 1) Organization uniqueness: tax_number + country_id
        org_query = select(Organization).where(
            Organization.tax_number == self.request_dto.tax_number,
            Organization.country_id == self.request_dto.country_id,
        )
        org_result = await self.db_session.execute(org_query)
        organization = org_result.scalar_one_or_none()
        if organization is None:
            message = "Country of Registration and Tax Number is unique"
            return ValidateOrganizationUniquenessResponseDto(
                    is_valid=True, 
                    message=message, 
                    existing_organization=None,
                    existing_organization_persona=None,
                    existing_organization_user=None,
                    action=OrganizationAction.CREATE_ORGANIZATION.value,
                )
        # Get organization summary
        organization_country_query = select(TenantLocation).where(TenantLocation.id == organization.country_id)
        organization_country_result = await self.db_session.execute(organization_country_query)
        organization_country = organization_country_result.scalar_one_or_none()
        organization_details = {
            "id": organization.id,
            "legal_name": organization.legal_name,
            "trade_name": organization.trade_name,
            "tax_number": organization.tax_number,
            "country_details": {
                "id": organization_country.id,
                "name": organization_country.name,
                "code": organization_country.country_code,
            },
        }
        organization_summary = OrganizationReadSummary.model_validate(organization_details).to_dict()

        # 2) Persona validation for that Tenant (buyer/seller)
        persona_query = select(OrganizationPersona).where(
            OrganizationPersona.organization_id == organization.id,
            OrganizationPersona.persona_type == self.request_dto.persona_type,
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id,
        )
        persona_result = await self.db_session.execute(persona_query)
        persona = persona_result.scalar_one_or_none()
        if persona is None:
            message = "Organisation exists in another Entity, will be linked to the new Entity"
            return ValidateOrganizationUniquenessResponseDto(
                    is_valid=False, message=message, 
                    existing_organization=organization_summary,
                    existing_organization_persona=None,
                    existing_organization_user=None,
                    action=OrganizationAction.CREATE_ORGANIZATION_PERSONA.value,
                )

        tenant_entity_query = select(TenantEntity).where(TenantEntity.id == self.tenant_entity_id)
        tenant_entity_result = await self.db_session.execute(tenant_entity_query)
        tenant_entity = tenant_entity_result.scalar_one_or_none()
        tenant_entity_summary = TenantEntityReadSummary.model_validate(tenant_entity).to_dict()
        persona_summary = {
            "id": persona.id,
            "organization_id": persona.organization_id,
            "persona_type": persona.persona_type,
            "tenant_entity": tenant_entity_summary,
            "organization": organization_summary,
            "business_name": persona.business_name,
            "business_type": persona.business_type,
            "state": persona.state
        }
        organization_persona_summary = OrganizationPersonaReadSummary.model_validate(persona_summary).to_dict()
        message = "Customer Already Added"

        # 4) Organization user association check
        user_assoc_query = select(OrganizationUser).where(
            OrganizationUser.organization_id == organization.id,
            OrganizationUser.organization_persona_id == persona.id,
            OrganizationUser.user_id == self.current_user_id,
        )
        user_assoc_result = await self.db_session.execute(user_assoc_query)
        user_association = user_assoc_result.scalar_one_or_none()

        if user_association is None:
            message = "Organisation exists in another Entity, will be linked"
            return ValidateOrganizationUniquenessResponseDto(
                is_valid=False, 
                message=message,
                existing_organization=organization_summary,
                existing_organization_persona=organization_persona_summary,
                existing_organization_user=None,
                action=OrganizationAction.CREATE_ORGANIZATION_USER.value,
            )

        organization_user_query = select(OrganizationUser).where(OrganizationUser.id == user_association.id)
        organization_user_result = await self.db_session.execute(organization_user_query)
        organization_user = organization_user_result.scalar_one_or_none()
        organization_user_read_summary = OrganizationUserReadSummary.model_validate(organization_user).to_dict()

        if user_association is not None:
            message = "User is already tagged as an organization user, will be tagged"
            organization_persona_summary = OrganizationPersonaReadSummary.model_validate(persona_summary).to_dict()
            return ValidateOrganizationUniquenessResponseDto(
                is_valid=False, 
                message=message, 
                existing_organization=organization_summary, 
                existing_organization_persona=organization_persona_summary,
                existing_organization_user=organization_user_read_summary,
                action=None,
            )

        return ValidateOrganizationUniquenessResponseDto(
            is_valid=True, 
            message="", 
            existing_organization=organization_summary, 
            existing_organization_persona=organization_persona_summary,
            existing_organization_user=organization_user_read_summary,
            action=None,
        )
