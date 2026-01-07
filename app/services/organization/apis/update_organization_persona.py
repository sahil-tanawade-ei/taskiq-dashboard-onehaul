from fastapi import Request

from app.db.transaction import transaction
from app.services.organization.commands.update_organization_persona import UpdateOrganizationPersona
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.update_organization_persona import (
    UpdateOrganizationPersonaRequestDto,
    UpdateOrganizationPersonaResponseDto,
)

router = OrganizationApiRouter()


@router.post("/update_organization_persona", response_model=UpdateOrganizationPersonaResponseDto)
async def update_organization_persona(request: Request, request_dto: UpdateOrganizationPersonaRequestDto):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    async with transaction(db_session):
        command = UpdateOrganizationPersona(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id)
        response = await command.execute()
        return response
