from fastapi import Request

from app.services.organization.commands.fetch_organization_persona_navigation import (
    FetchOrganizationPersonaNavigation,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.fetch_organization_persona_navigation import (
    FetchOrganizationPersonaNavigationRequestDto,
    FetchOrganizationPersonaNavigationResponseDto,
)

router = OrganizationApiRouter()


@router.post(
    "/fetch_organization_persona_navigation",
    response_model=FetchOrganizationPersonaNavigationResponseDto,
)
async def fetch_organization_persona_navigation(
    request: Request, request_dto: FetchOrganizationPersonaNavigationRequestDto
):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    command = FetchOrganizationPersonaNavigation(
        request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id
    )
    return await command.execute()

