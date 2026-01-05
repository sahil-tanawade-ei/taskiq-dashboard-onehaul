from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.create_search_sea_fcl_freight_rate_card_schema import (
    CreateSearchSeaFclFreightRateCardRequest,
    CreateSearchSeaFclFreightRateCardResponse,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardCreate,
)


class CreateSearchSeaFclFreightRateCard(AsyncBaseCommand):

    def __init__(self, request_dto: CreateSearchSeaFclFreightRateCardRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightRateCardRepository(db_session=db_session)

    async def execute(self) -> CreateSearchSeaFclFreightRateCardResponse:
        create_dto = SearchSeaFclFreightRateCardCreate(**self.request_dto.to_dict())
        rate_card = await self.repo.create_rate_card(create_dto)

        return CreateSearchSeaFclFreightRateCardResponse.model_validate(rate_card)

