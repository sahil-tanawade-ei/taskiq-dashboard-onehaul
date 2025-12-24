from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardCreate,
    SearchSeaFclFreightRateCardRead,
)


class SearchSeaFclFreightRateCardRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchSeaFclFreightRateCard)
        self.db_session = db_session

    async def create_rate_card(self, payload: SearchSeaFclFreightRateCardCreate) -> SearchSeaFclFreightRateCardRead:
        try:
            payload = payload.model_dump(mode="python")

            rate_card = SearchSeaFclFreightRateCard(**payload)

            await self.add_and_flush(rate_card)

            return SearchSeaFclFreightRateCardRead.model_validate(rate_card)
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating rate card: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during rate card creation: {e!s}") from e
