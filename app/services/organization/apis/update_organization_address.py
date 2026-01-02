from starlette.requests import Request

from app.services.organization.commands.update_organization_address import UpdateOrganizationAddress
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.update_organization_address import (
    UpdateOrganizationAddressRequestDto,
    UpdateOrganizationAddressResponseDto,
)


router = OrganizationApiRouter()


@router.put("/update_organization_address", response_model=UpdateOrganizationAddressResponseDto)
async def update_organization_address(request: Request, request_dto: UpdateOrganizationAddressRequestDto):
    db_session = request.state.db_session

    result = await UpdateOrganizationAddress(request_dto=request_dto, db_session=db_session).run()

    return result

