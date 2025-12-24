from fastapi import Request

from app.services.organization.commands.list_organizations import ListOrganizations
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organizations import (
    ListOrganizationsRequestDto,
    ListOrganizationsResponseDto,
)


router = OrganizationApiRouter()


@router.post("/list_organizations", response_model=ListOrganizationsResponseDto)
async def list_organizations(request: Request, request_dto: ListOrganizationsRequestDto):
    db_session = request.state.db_session
    return await ListOrganizations(request_dto=request_dto, db_session=db_session).execute()