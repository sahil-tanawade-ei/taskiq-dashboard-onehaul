from fastapi import Query, Request

from app.services.organization.commands.get_organization_stakeholders import (
    GetOrganizationStakeholders,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.get_organization_stakeholders import (
    GetOrganizationStakeholdersResponseDto,
)

router = OrganizationApiRouter()


@router.get("/get_organization_stakeholders", response_model=GetOrganizationStakeholdersResponseDto)
async def get_organization_stakeholders(request: Request, organization_persona_id: int = Query(...)):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await GetOrganizationStakeholders(organization_persona_id=organization_persona_id, db_session=db_session, tenant_entity_id=tenant_entity_id).execute()

