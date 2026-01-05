from fastapi import Request

from app.db.transaction import transaction
from app.services.organization.commands.create_organization import CreateOrganization
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization import (
    CreateOrganizationRequestDto,
    CreateOrganizationResponseDto,
)

router = OrganizationApiRouter()


@router.post("/create_organization", response_model=CreateOrganizationResponseDto)
async def create_organization(request: Request, request_dto: CreateOrganizationRequestDto):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    current_user_id = int(request.state.user_id)

    async with transaction(db_session):
        command = CreateOrganization(
            request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id,
            current_user_id=current_user_id,
            request=request,
        )
        response = await command.run()
        return response
