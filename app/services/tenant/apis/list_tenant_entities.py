from fastapi import Request

from app.core.error_handler import AppValidationError
from app.services.tenant.commands.list_tenant_entities import ListTenantEntities
from app.services.tenant.schemas.list_tenant_entities import (
    ListTenantEntitiesRequestDto,
    ListTenantEntitiesResponseDto,
)
from app.services.tenant.tenant_api_router import TenantApiRouter

router = TenantApiRouter()


@router.post("/list_tenant_entities", response_model=ListTenantEntitiesResponseDto)
async def list_tenant_entities(request: Request, request_dto: ListTenantEntitiesRequestDto):
    db_session = request.state.db_session
    return await ListTenantEntities(request_dto, db_session).execute()
