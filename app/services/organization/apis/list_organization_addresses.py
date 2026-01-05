from fastapi import Query, Request

from app.services.organization.commands.list_organization_addresses import ListOrganizationAddresses
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_addresses import (
    ListOrganizationAddressesRequestDto,
    ListOrganizationAddressesResponseDto,
)


router = OrganizationApiRouter()


@router.post("/list_organization_addresses", response_model=ListOrganizationAddressesResponseDto)
async def list_organization_addresses(request: Request, request_dto: ListOrganizationAddressesRequestDto = None):
    db_session = request.state.db_session
    if request_dto is None:
        request_dto = ListOrganizationAddressesRequestDto()
    tenant_entity_id = int(request.state.current_tenant_entity_id)
    return await ListOrganizationAddresses(request_dto=request_dto, db_session=db_session, tenant_entity_id=tenant_entity_id).execute()

