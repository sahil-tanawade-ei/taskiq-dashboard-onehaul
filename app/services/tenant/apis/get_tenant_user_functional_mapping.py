from fastapi import Query, Depends
from starlette.requests import Request

from app.db.transaction import transaction
from app.services.tenant.schemas.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMappingRequest,
    GetTenantUserFunctionalMappingResponse,
)
from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.get_tenant_user_functional_mapping import (
    GetTenantUserFunctionalMapping,
)

router = TenantApiRouter()


def create_request_dto(
        tenant_user_id: int = Query(..., description="ID of the tenant user"),
        include_branches: bool = Query(False, description="Include branch information"),
        include_product_seats: bool = Query(False, description="Include product seat information")
) -> GetTenantUserFunctionalMappingRequest:
    return GetTenantUserFunctionalMappingRequest(
        tenant_user_id=tenant_user_id,
        include_branches=include_branches,
        include_product_seats=include_product_seats
    )


@router.get("/get_tenant_user_functional_mapping", response_model=GetTenantUserFunctionalMappingResponse)
async def get_tenant_user_functional_mapping(
        request: Request,
        request_dto: GetTenantUserFunctionalMappingRequest = Depends(create_request_dto)
) -> GetTenantUserFunctionalMappingResponse:
    db_session = request.state.db_session

    async with transaction(db_session):
        command = GetTenantUserFunctionalMapping(request_dto=request_dto, db_session=db_session)
        return await command.run()
