from starlette.requests import Request

from app.db.transaction import transaction
from app.services.currencies.commands.create_tenant_currency import CreateTenantCurrency
from app.services.currencies.currency_api_router import CurrencyApiRouter
from app.services.currencies.schemas.create_tenant_currency import (
    CreateTenantCurrencyRequest,
    CreateTenantCurrencyResponse,
)

router = CurrencyApiRouter()


@router.post("/create_tenant_currency", response_model=CreateTenantCurrencyResponse)
async def create_tenant_currency(request: Request, request_dto: CreateTenantCurrencyRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateTenantCurrency(request_dto=request_dto, db_session=db_session)
        return await command.run()
