from fastapi import Query, Request

from app.services.organization.commands.list_organization_users import ListOrganizationUsers
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_users import (
    ListOrganizationUsersRequestDto,
    ListOrganizationUsersResponseDto,
)

router = OrganizationApiRouter()


@router.post("/list_organization_users", response_model=ListOrganizationUsersResponseDto)
async def list_organization_users(request: Request, request_dto: ListOrganizationUsersRequestDto = None):
    db_session = request.state.db_session
    if request_dto is None:
        request_dto = ListOrganizationUsersRequestDto()
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await ListOrganizationUsers(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id).execute()
