from fastapi import Request

from app.services.organization.commands.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniqueness,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniquenessRequestDto,
    ValidateOrganizationUserUniquenessResponseDto,
)


router = OrganizationApiRouter()


@router.post(
    "/validate_organization_user_uniqueness",
    response_model=ValidateOrganizationUserUniquenessResponseDto,
)
async def validate_organization_user_uniqueness(
    request: Request, request_dto: ValidateOrganizationUserUniquenessRequestDto
):
    db_session = request.state.db_session
    return await ValidateOrganizationUserUniqueness(request_dto=request_dto, db_session=db_session).run()

