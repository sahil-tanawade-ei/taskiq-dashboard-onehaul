from fastapi import Request

from app.services.organization.commands.list_organization_personas import ListOrganizationPersonas
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_personas import (
    ListOrganizationPersonasRequestDto,
    ListOrganizationPersonasResponseDto,
)


router = OrganizationApiRouter()


@router.post("/list_organization_personas", response_model=ListOrganizationPersonasResponseDto)
async def list_organization_personas(request: Request, request_dto: ListOrganizationPersonasRequestDto):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await ListOrganizationPersonas(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id).execute()

