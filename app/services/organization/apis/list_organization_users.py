from fastapi import Request

from app.services.organization.commands.list_organization_users import ListOrganizationUsers
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_users import (
    ListOrganizationUsersRequestDto,
    ListOrganizationUsersResponseDto,
)

router = OrganizationApiRouter()


@router.post("/list_organization_users", response_model=ListOrganizationUsersResponseDto)
async def list_organizations(request: Request, request_dto: ListOrganizationUsersRequestDto):
    db_session = request.state.db_session
    return await ListOrganizationUsers(request_dto, db_session).run()
