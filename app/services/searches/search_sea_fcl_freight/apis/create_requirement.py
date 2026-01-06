from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.db.transaction import transaction
from app.services.searches.commands.create_search import CreateSearch
from app.services.searches.schemas.create_search_schema import CreateSearchRequest
from app.services.searches.search_sea_fcl_freight.commands.create_requirement import (
    CreateSearchSeaFclFreightRequirement,
)
from app.services.searches.search_sea_fcl_freight.commands.fetch_search_sea_fcl_freight_rates import (
    FetchSearchSeaFclFreightRates,
)
from app.services.searches.search_sea_fcl_freight.commands.save_sea_fcl_freight_rate_cards import (
    SaveSeaFclFreightRateCards,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_search_sea_fcl_freight_requirement_schema import (
    CreateSearchSeaFclFreightRequirementRequest,
    CreateSearchSeaFclFreightRequirementResponse,
)
from app.services.searches.search_sea_fcl_freight.schemas.save_sea_fcl_freight_rate_cards_schema import (
    SaveSeaFclFreightRateCardsRequest,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementRead,
)
from app.services.searches.search_sea_fcl_freight.search_sea_fcl_freight_api_router import (
    SearchSeaFclFreightApiRouter,
)

router = SearchSeaFclFreightApiRouter()


@router.post("/create_requirement", response_model=CreateSearchSeaFclFreightRequirementResponse)
async def create_search_sea_fcl_freight_requirement(request: Request,
                                                    request_dto: CreateSearchSeaFclFreightRequirementRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        if request_dto.search_id:
            await deactivate_existing_cards(request_dto.search_id, db_session)

        if not request_dto.search_id and request_dto.search_details:
            search = await _create_search(request_dto, db_session, request)
            request_dto.search_id = search.id

        requirement_dto = CreateSearchSeaFclFreightRequirementRequest.model_validate(request_dto)

        command = CreateSearchSeaFclFreightRequirement(request_dto=requirement_dto, db_session=db_session)

        result = await command.run()

        requirement_read = SearchSeaFclFreightRequirementRead(**result.to_dict())

        await _create_rate_cards(requirement_read, db_session)

        await db_session.commit()

        return CreateSearchSeaFclFreightRequirementResponse.model_validate(
            result
        )


async def _create_rate_cards(requirement_read, db_session):
    response = await  _fetch_rates(requirement=requirement_read, db_session=db_session)

    rates = response.get('rates_data')

    if not rates or not rates.rates:
        return

    rates = rates.rates

    search_routes_plans = response.get('search_routes_plans_data')

    rates = merge_rates(requirement_read, rates)

    await save_rate_cards(requirement_read, rates, search_routes_plans, db_session)


async def _create_search(request_dto, db_session, request):
    dto = CreateSearchRequest.model_validate(request_dto.search_details)
    dto.created_by_user_id = request.state.user_id
    return await CreateSearch(request_dto=dto, db_session=db_session).run()


async def _fetch_rates(requirement: SearchSeaFclFreightRequirementRead, db_session):
    response = await FetchSearchSeaFclFreightRates(requirement_read=requirement, db_session=db_session).run()
    return response


def merge_rates(requirement_read, rates):
    for rate in rates:
        key = set_merging_keys(rate)
        rate.rate_merging_key = key

    from collections import defaultdict

    merged: dict[str, list] = defaultdict(list)

    for rate in rates:
        key = set_merging_keys(rate)
        merged[key].append(rate)

    containers_count = len(requirement_read.containers_attributes)

    merged = dict(merged)
    response = {}
    for merging_key, merging_values in merged.items():
        response[merging_key] = merging_values[0:containers_count]
    return response


async def save_rate_cards(requirement_read, rates, search_routes_plans, db_session):
    request_dto = SaveSeaFclFreightRateCardsRequest(rates=rates, requirement=requirement_read,
                                                    search_routes_plans=search_routes_plans)

    await SaveSeaFclFreightRateCards(request_dto=request_dto, db_session=db_session).run()


def set_merging_keys(rate):
    version_data = rate.version_data

    validity_start_date = version_data.validity_start_date.strftime("%Y%m%d")
    validity_end_date = version_data.validity_end_date.strftime("%Y%m%d")

    operator_id = rate.operator_id
    commodity_id = rate.commodity_id
    trade_type = rate.trade_type

    movement_type = rate.movement_type

    return f"{validity_start_date}|{validity_end_date}|{operator_id}|{commodity_id}|{movement_type}|{trade_type}"


async def deactivate_existing_cards(search_id: int, db_session: AsyncSession):
    await SearchSeaFclFreightRateCardRepository(db_session).deactivate_rate_cards_by_search_id(search_id)
