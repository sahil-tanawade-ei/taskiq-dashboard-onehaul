from starlette.requests import Request

from app.services.organization.commands.create_organization_address_poc import (
    CreateOrganizationAddressPoc,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization_address_poc import (
    CreateOrganizationAddressPocResponseDto,
    OrganizationAddressPocCreateRequestDto,
)

router = OrganizationApiRouter()


@router.post("/create_organization_address_poc", response_model=CreateOrganizationAddressPocResponseDto)
async def create_organization_address_poc(request: Request, request_dto: OrganizationAddressPocCreateRequestDto):
    db_session = request.state.db_session

    return await CreateOrganizationAddressPoc(request_dto=request_dto, db_session=db_session).run()

