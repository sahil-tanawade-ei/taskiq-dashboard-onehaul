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


class GetOrganizationStakeholders(AsyncBaseCommand):
    def __init__(self, organization_persona_id: int, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.organization_persona_id = organization_persona_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> GetOrganizationStakeholdersResponseDto:
        query = select(OrganizationPersona).where(
            OrganizationPersona.id == self.organization_persona_id
        ).options(
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(
                OrganizationStakeholder.stakeholder
            ),
            selectinload(OrganizationPersona.organization_stakeholders).selectinload(
                OrganizationStakeholder.organization_user
            ).selectinload(
                OrganizationUser.user
            ),
        )

        result = await self.db_session.execute(query)
        op = result.scalar_one_or_none()

        if not op:
            raise AppNotFoundError(f"Organization persona with id {self.organization_persona_id} not found")

        stakeholders = []
        if op.organization_stakeholders:
            for os in op.organization_stakeholders:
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
                        "alternate_mobile_country_code": os.organization_user.user.alternate_mobile_country_code,
                    } if os.organization_user else None,
                    "state": os.state,
                    "stakeholder_type": os.stakeholder_type,
                    "stakeholder_rm_ids": os.stakeholder_rm_ids,
                    "functional_mapping_id": os.functional_mapping_id,
                    "service_type": os.service_type,
                }
                stakeholders.append(OrganizationStakeholderReadSummary.model_validate(stakeholder_data))

        return GetOrganizationStakeholdersResponseDto(data=stakeholders)

