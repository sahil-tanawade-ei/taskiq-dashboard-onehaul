from starlette.requests import Request

from app.db.transaction import transaction
from app.services.commodities.commands.import_commodities_from_utility import (
    ImportCommoditiesFromUtility,
)
from app.services.commodities.commodity_api_router import CommodityApiRouter

router = CommodityApiRouter()


@router.post("/import_commodities_from_utility")
async def create_tenant_commodity(request: Request):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = ImportCommoditiesFromUtility(db_session=db_session)
        return await command.run()
