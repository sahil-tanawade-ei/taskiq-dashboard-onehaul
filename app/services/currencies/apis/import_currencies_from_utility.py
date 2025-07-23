from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.db.transaction import transaction
from app.services.currencies.commands.import_currencies_from_utility import ImportCurrenciesFromUtility
from app.services.currencies.currency_api_router import CurrencyApiRouter
from app.services.currencies.schemas.import_currencies_from_utility import ImportCurrenciesFromUtilityResponse

router = CurrencyApiRouter()


@router.post("/import_currencies", response_model=ImportCurrenciesFromUtilityResponse)
async def import_currencies_from_utility(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ImportCurrenciesFromUtility(db_session=db_session)
        return await command.execute()
