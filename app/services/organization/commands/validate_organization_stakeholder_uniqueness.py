from sqlalchemy import and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.organization_enums import OrganizationStakeholderState
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_stakeholder import OrganizationStakeholder
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.organization_stakeholder import OrganizationStakeholderReadSummary
from app.services.organization.schemas.validate_organization_stakeholder_uniqueness import (
    ValidateOrganizationStakeholderUniquenessRequestDto,
    ValidateOrganizationStakeholderUniquenessResponseDto,
)
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.users.models.user import User
from app.core.error_handler import AppNotFoundError
from app.constants.enums.organization_enums import OrganizationStakeholderType, OrganizationStakeholderTypeGroup
from app.core.error_handler import AppValidationError
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary
from app.services.users.schemas.user_schema import UserReadSummary
from utility_app.constants.enums.global_enums import ServiceType


class ValidateOrganizationStakeholderUniqueness(AsyncBaseCommand):
    def __init__(
        self,
        request_dto: ValidateOrganizationStakeholderUniquenessRequestDto,
        db_session: AsyncSession,
        tenant_entity_id: int,
    ):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)
        self.tenant_entity_id = tenant_entity_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> ValidateOrganizationStakeholderUniquenessResponseDto:
        persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(
            organization_persona_id=self.request_dto.organization_persona_id,
            tenant_entity_id=self.tenant_entity_id
        )
        if not persona:
            raise AppNotFoundError(f"Organization persona with id {self.request_dto.organization_persona_id} not found")

        if self.request_dto.organization_user_id is None and self.request_dto.stakeholder_type in OrganizationStakeholderTypeGroup.SALES_STAKEHOLDERS.value:
            raise AppValidationError("Organization user id is required for sales stakeholders")

        conditions = [
            OrganizationStakeholder.organization_persona_id == self.request_dto.organization_persona_id,
            OrganizationStakeholder.is_default == True,
            OrganizationStakeholder.stakeholder_type == self.request_dto.stakeholder_type,
            OrganizationStakeholder.organization_user_id == self.request_dto.organization_user_id,
            OrganizationStakeholder.service_type == self.request_dto.service_type,
            OrganizationStakeholder.state == OrganizationStakeholderState.ACTIVE.value,
        ]

        query = select(OrganizationStakeholder).where(and_(*conditions)).options(
            selectinload(OrganizationStakeholder.stakeholder),
            selectinload(OrganizationStakeholder.organization_user).selectinload(OrganizationUser.user)
        )
        result = await self.db_session.execute(query)
        existing_stakeholder = result.scalar_one_or_none()

        if existing_stakeholder is None:
            return ValidateOrganizationStakeholderUniquenessResponseDto(
                is_valid=True,
                message="Stakeholder combination is unique",
                description="Stakeholder combination is unique",
                existing_stakeholder=None,
            )

        # Build stakeholder data for response
        stakeholder_user_data = UserReadSummary.model_validate(existing_stakeholder.stakeholder)
        
        # Handle organization_user - it can be None
        organization_user_data = None
        organization_user_name = None
        if existing_stakeholder.organization_user:
            organization_user_data = OrganizationUserReadSummary.model_validate(existing_stakeholder.organization_user)
            organization_user_name = organization_user_data.user.name if organization_user_data.user else None

        stakeholder_data = {
            "id": existing_stakeholder.id,
            "stakeholder_id": existing_stakeholder.stakeholder_id,
            "stakeholder": stakeholder_user_data,
            "organization_user": organization_user_data,
            "service_type": existing_stakeholder.service_type,
            "stakeholder_type": existing_stakeholder.stakeholder_type,
            "created_at": existing_stakeholder.created_at,
            "state": existing_stakeholder.state,
            "stakeholder_rm_ids": existing_stakeholder.stakeholder_rm_ids,
            "functional_mapping_id": existing_stakeholder.functional_mapping_id,
            "functional_mapping": None,
        }

        existing_stakeholder_data = OrganizationStakeholderReadSummary.model_validate(stakeholder_data)
        if existing_stakeholder is not None:
            stakeholder_type = existing_stakeholder_data.stakeholder_type.capitalize().replace("_", " ")
            service_type = existing_stakeholder_data.service_type.capitalize().replace("_", " ")
            return ValidateOrganizationStakeholderUniquenessResponseDto(
                is_valid=False,
                message="Default stakeholder already exists.",
                description=f"A default stakeholder with the same Stakeholder Type ({stakeholder_type}), Organization User ({organization_user_name}), and Service Type ({service_type}) already exists for this organization persona",
                existing_stakeholder=existing_stakeholder_data
            )

        return ValidateOrganizationStakeholderUniquenessResponseDto(
            is_valid=False,
            message="",
            description="",
            existing_stakeholder=None
        )

