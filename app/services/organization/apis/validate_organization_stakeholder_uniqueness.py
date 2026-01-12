from fastapi import Request

from app.services.organization.commands.validate_organization_stakeholder_uniqueness import (
    ValidateOrganizationStakeholderUniqueness,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.validate_organization_stakeholder_uniqueness import (
    ValidateOrganizationStakeholderUniquenessRequestDto,
    ValidateOrganizationStakeholderUniquenessResponseDto,
)

router = OrganizationApiRouter()


@router.post(
    "/validate_organization_stakeholder_uniqueness",
    response_model=ValidateOrganizationStakeholderUniquenessResponseDto,
)
async def validate_organization_stakeholder_uniqueness(
    request: Request, request_dto: ValidateOrganizationStakeholderUniquenessRequestDto
):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await ValidateOrganizationStakeholderUniqueness(
        request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id
    ).run()

