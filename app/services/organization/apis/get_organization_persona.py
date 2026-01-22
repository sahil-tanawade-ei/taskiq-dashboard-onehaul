from fastapi import Query, Request

from app.services.organization.commands.get_organization_persona import GetOrganizationPersona
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.get_organization_persona import (
    GetOrganizationPersonaRequestDto,
    GetOrganizationPersonaResponseDto,
)

router = OrganizationApiRouter()


@router.get("/get_organization_persona", response_model=GetOrganizationPersonaResponseDto)
async def get_organization_persona(request: Request, organization_persona_id: int = Query(...)):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)

    request_dto = GetOrganizationPersonaRequestDto(organization_persona_id=organization_persona_id, tenant_entity_id=tenant_entity_id)
    command = GetOrganizationPersona(request_dto=request_dto, db_session=db_session)

    response = await command.run()

    return response

