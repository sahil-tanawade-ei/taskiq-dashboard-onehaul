from app.extensions.base_schema import BaseSchema
from app.services.organization.schemas.organization_stakeholder import (
    OrganizationStakeholderReadSummary,
)


class GetOrganizationStakeholdersResponseDto(BaseSchema):
    data: list[OrganizationStakeholderReadSummary]

