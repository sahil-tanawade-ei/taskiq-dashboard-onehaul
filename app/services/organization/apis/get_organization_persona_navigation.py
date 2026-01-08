from fastapi import Query, Request

from app.services.organization.commands.get_organization_persona_navigation import (
    GetOrganizationPersonaNavigation,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.get_organization_persona_navigation import (
    GetOrganizationPersonaNavigationRequestDto,
    GetOrganizationPersonaNavigationResponseDto,
)
from app.constants.enums.organization_enums import OrganizationPersonaState


router = OrganizationApiRouter()


@router.get(
    "/get_organization_persona_navigation",
    response_model=GetOrganizationPersonaNavigationResponseDto,
)
async def get_organization_persona_navigation(
    request: Request, organization_persona_id: int = Query(...), state: OrganizationPersonaState = Query(...)
):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    request_dto = GetOrganizationPersonaNavigationRequestDto(
        organization_persona_id=organization_persona_id,
        state=state
    )
    command = GetOrganizationPersonaNavigation(
        request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id
    )
    return await command.execute()

