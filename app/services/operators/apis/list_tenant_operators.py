from starlette.requests import Request

from app.services.operators.commands.list_tenant_operators import ListTenantOperators
from app.services.operators.operator_api_router import OperatorApiRouter
from app.services.operators.schemas.list_tenant_operators import (
    ListTenantOperatorsRequestDto,
    ListTenantOperatorsResponseDto,
)

router = OperatorApiRouter()


@router.post("/list_tenant_operators", response_model=ListTenantOperatorsResponseDto)
async def list_tenant_operators(request: Request, request_dto: ListTenantOperatorsRequestDto):
    db_session = request.state.db_session

    command = ListTenantOperators(request_dto=request_dto, db_session=db_session)
    return await command.run()
