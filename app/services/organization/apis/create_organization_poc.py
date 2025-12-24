from starlette.requests import Request

from app.services.organization.commands.create_organization_poc import CreateOrganizationPoc
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization_poc import (
    CreateOrganizationPocRequestDto,
    CreateOrganizationPocResponseDto,
)


router = OrganizationApiRouter()


@router.post("/create_organization_poc", response_model=CreateOrganizationPocResponseDto)
async def create_organization_poc(request: Request, request_dto: CreateOrganizationPocRequestDto):
    db_session = request.state.db_session

    return await CreateOrganizationPoc(request_dto=request_dto, db_session=db_session).run()

