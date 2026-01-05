from starlette.requests import Request

from app.services.organization.commands.list_organization_user_persona_tags import (
    ListOrganizationUserPersonaTags,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_user_persona_tags import (
    ListOrganizationUserPersonaTagsRequestDto,
    ListOrganizationUserPersonaTagsResponseDto,
)

router = OrganizationApiRouter()


@router.post("/list_organization_user_persona_tags", response_model=ListOrganizationUserPersonaTagsResponseDto)
async def list_organization_user_persona_tags(
    request: Request, request_dto: ListOrganizationUserPersonaTagsRequestDto
) -> ListOrganizationUserPersonaTagsResponseDto:
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    command = ListOrganizationUserPersonaTags(request_dto=request_dto, tenant_entity_id=tenant_entity_id, db_session=db_session)
    return await command.execute()

