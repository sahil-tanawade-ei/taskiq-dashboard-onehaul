from starlette.requests import Request

from app.db.transaction import transaction
from app.services.operators.commands.create_tenant_operator import CreateTenantOperator
from app.services.operators.operator_api_router import OperatorApiRouter
from app.services.operators.schemas.create_tenant_operator import (
    CreateTenantOperatorRequest,
    CreateTenantOperatorResponse,
)

router = OperatorApiRouter()


@router.post("/create_tenant_operator", response_model=CreateTenantOperatorResponse)
async def create_tenant_operator(request: Request, request_dto: CreateTenantOperatorRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateTenantOperator(request_dto=request_dto, db_session=db_session)
        return await command.run()
