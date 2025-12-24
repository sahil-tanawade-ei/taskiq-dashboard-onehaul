from starlette.requests import Request

from app.services.organization.commands.create_organization_address import CreateOrganizationAddress
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization_address import (
    CreateOrganizationAddressRequestDto,
    CreateOrganizationAddressResponseDto,
)


router = OrganizationApiRouter()


@router.post("/create_organization_address", response_model=CreateOrganizationAddressResponseDto)
async def create_organization_address(request: Request, request_dto: CreateOrganizationAddressRequestDto):
    db_session = request.state.db_session

    result = await CreateOrganizationAddress(request_dto=request_dto, db_session=db_session).run()

    return result


