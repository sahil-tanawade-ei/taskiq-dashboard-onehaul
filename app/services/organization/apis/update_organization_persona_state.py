from fastapi import Request

from app.db.transaction import transaction
from app.services.organization.commands.update_organization_persona_state import (
    UpdateOrganizationPersonaState,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.update_organization_persona_status import (
    UpdateOrganizationPersonaStateRequestDto,
    UpdateOrganizationPersonaStateResponseDto,
)

router = OrganizationApiRouter()


@router.put("/update_organization_persona_state", response_model=UpdateOrganizationPersonaStateResponseDto)
async def update_organization_persona_state(request: Request, request_dto: UpdateOrganizationPersonaStateRequestDto):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    async with transaction(db_session):
        command = UpdateOrganizationPersonaState(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id)
        response = await command.execute()
        return response

