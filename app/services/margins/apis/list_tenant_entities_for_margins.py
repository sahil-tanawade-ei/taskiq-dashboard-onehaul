from starlette.requests import Request

from app.services.margins.commands.list_tenant_entities_for_margins import (
    ListTenantEntitiesForMargins,
)
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.list_tenant_entities_for_margins import (
    ListTenantEntitiesForMarginsRequestDto,
    ListTenantEntitiesForMarginsResponseDto,
)

router = MarginAPIRouter()

@router.post("/list_tenant_entities_for_margins", response_model=ListTenantEntitiesForMarginsResponseDto)
async def list_tenant_entities_for_margins(request: Request, request_dto: ListTenantEntitiesForMarginsRequestDto):
    db_session = request.state.db_session
    command = ListTenantEntitiesForMargins(request_dto=request_dto, db_session=db_session)
    response = await command.execute()
    return response
