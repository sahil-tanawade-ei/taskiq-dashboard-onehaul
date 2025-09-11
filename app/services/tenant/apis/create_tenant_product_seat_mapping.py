from fastapi import APIRouter
from starlette.requests import Request

from app.services.tenant.tenant_api_router import TenantApiRouter
from app.services.tenant.commands.create_tenant_product_seat_mapping import CreateTenantProductSeatMapping
from app.services.tenant.schemas.create_tenant_product_seat_mapping_schema import (
    CreateTenantProductSeatMappingRequest,
    CreateTenantProductSeatMappingResponse,
)

router = TenantApiRouter()

@router.post("/create_tenant_product_seat_mapping", response_model=CreateTenantProductSeatMappingResponse)
async def create_tenant_product_seat_mapping(
    request: Request,
    request_dto: CreateTenantProductSeatMappingRequest
):
    db_session = request.state.db_session
    result = await CreateTenantProductSeatMapping(request_dto, db_session).execute()
    return result

