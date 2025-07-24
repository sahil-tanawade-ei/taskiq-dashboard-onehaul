from fastapi import Request

from app.services.organization.commands.list_organization_users import ListOrganizationUsers
from app.services.organization.schemas.list_organizations import ListOrganizationsResponseDto, ListOrganizationsRequestDto
from app.services.organization.organization_api_router import OrganizationApiRouter


router = OrganizationApiRouter()

@router.post("/list_organization_users", response_model = ListOrganizationsResponseDto)
async def list_organizations(request: Request, request_dto: ListOrganizationsRequestDto):
    db_session = request.state.db_session
    return await ListOrganizationUsers(request_dto, db_session).execute()
