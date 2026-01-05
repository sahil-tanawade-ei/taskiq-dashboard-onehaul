from fastapi import Request

from app.services.organization.commands.validate_organization_uniqueness import (
    ValidateOrganizationUniqueness,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.validate_organization_uniqueness import (
    ValidateOrganizationUniquenessRequestDto,
    ValidateOrganizationUniquenessResponseDto,
)

router = OrganizationApiRouter()


@router.post(
    "/validate_organization_uniqueness",
    response_model=ValidateOrganizationUniquenessResponseDto,
)
async def validate_organization_uniqueness(
    request: Request, request_dto: ValidateOrganizationUniquenessRequestDto
):
    db_session = request.state.db_session
    tenant_entity_id = int( request.state.current_tenant_entity_id)
    current_user_id = int(request.state.user_id)
    return await ValidateOrganizationUniqueness(request_dto=request_dto, current_user_id=current_user_id, tenant_entity_id=tenant_entity_id, db_session=db_session).execute()
