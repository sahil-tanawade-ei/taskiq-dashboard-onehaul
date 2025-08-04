from starlette.requests import Request

from app.services.currencies.commands.list_tenant_currencies import ListTenantCurrencies
from app.services.currencies.currency_api_router import CurrencyApiRouter
from app.services.currencies.schemas.list_tenant_currencies import (
    ListTenantCurrenciesRequestDto,
    ListTenantCurrenciesResponseDto,
)

router = CurrencyApiRouter()


@router.post("/list_tenant_currencies", response_model=ListTenantCurrenciesResponseDto)
async def list_tenant_currencies(request: Request, request_dto: ListTenantCurrenciesRequestDto):
    db_session = request.state.db_session

    command = ListTenantCurrencies(request_dto=request_dto, db_session=db_session)
    return await command.run()
