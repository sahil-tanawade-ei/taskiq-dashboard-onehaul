from fastapi import Request

from app.services.organization.commands.list_organization_stakeholders import (
    ListOrganizationStakeholders,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_stakeholders import (
    ListOrganizationStakeholdersRequestDto,
    ListOrganizationStakeholdersResponseDto,
)

router = OrganizationApiRouter()


@router.post("/list_organization_stakeholders", response_model=ListOrganizationStakeholdersResponseDto)
async def list_organization_stakeholders(request: Request, request_dto: ListOrganizationStakeholdersRequestDto):
    db_session = request.state.db_session
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await ListOrganizationStakeholders(
        request_dto=request_dto,
        db_session=db_session,
        tenant_entity_id=tenant_entity_id
    ).execute()

