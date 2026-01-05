from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardUpdate,
)
from app.services.searches.search_sea_fcl_freight.schemas.update_search_sea_fcl_freight_rate_card_schema import (
    UpdateSearchSeaFclFreightRateCardRequest,
    UpdateSearchSeaFclFreightRateCardResponse,
)


class UpdateSearchSeaFclFreightRateCard(AsyncBaseCommand):

    def __init__(self, request_dto: UpdateSearchSeaFclFreightRateCardRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchSeaFclFreightRateCardRepository(db_session=db_session)

    async def execute(self) -> UpdateSearchSeaFclFreightRateCardResponse:
        update_payload = (
            self.request_dto.model_dump()
            if hasattr(self.request_dto, "model_dump")
            else self.request_dto.dict()
        )

        update_dto = SearchSeaFclFreightRateCardUpdate.model_validate(update_payload)

        rate_card = await self.repo.update_rate_card(update_dto)

        return UpdateSearchSeaFclFreightRateCardResponse.model_validate(rate_card)

