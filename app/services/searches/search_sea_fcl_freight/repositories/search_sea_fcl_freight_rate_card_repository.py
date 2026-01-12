from datetime import datetime

from sqlalchemy import update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from utility_app.constants.enums.global_enums import ServiceType
from app.constants.enums.rms_enums import SeaFclFreightRateMovementType
from app.constants.enums.search_sea_fcl_freight import SearchSeaFclFreightCardsState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import \
    SearchSeaFclFreightService
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_rate_card_schema import (
    SearchSeaFclFreightRateCardCreate,
    SearchSeaFclFreightRateCardRead,
    SearchSeaFclFreightRateCardUpdate,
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

    async def update_rate_card(self, payload: SearchSeaFclFreightRateCardUpdate) -> SearchSeaFclFreightRateCardRead:
        try:
            rate_card = await self.find_by_id(payload.id)
            if rate_card is None:
                raise AppDatabaseError(f"SearchSeaFclFreightRateCard with id {payload.id} not found")

            update_data = payload.model_dump() if hasattr(payload, 'model_dump') else payload.dict()
            update_data.pop('id', None)

            for key, value in update_data.items():
                if value is not None and hasattr(rate_card, key):
                    setattr(rate_card, key, value)

            await self.update_and_flush(rate_card)

            return SearchSeaFclFreightRateCardRead.model_validate(rate_card)

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating rate card: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during rate card update: {e!s}") from e

    async def deactivate_rate_cards_by_search_id(self, search_id: int) -> None:
        try:
            query = (
                update(SearchSeaFclFreightRateCard)
                .where(
                    SearchSeaFclFreightRateCard.search_id == search_id,
                    SearchSeaFclFreightRateCard.state == SearchSeaFclFreightCardsState.ACTIVE.value,
                )
                .values(state=SearchSeaFclFreightCardsState.INACTIVE.value)
            )

            await self.db_session.execute(query)


        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while deactivating rate cards: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during rate card deactivation: {e!s}") from e

    @staticmethod
    def apply_movement_type_filter(
            query,
            movement_types: SeaFclFreightRateMovementType | list[SeaFclFreightRateMovementType]
    ):
        if not isinstance(movement_types, list):
            movement_types = [movement_types]

        query = query.where(
            SearchSeaFclFreightRateCard.sea_fcl_freight_services.any(
                SearchSeaFclFreightService.movement_type.in_(movement_types)
            )
        )

        return query

    @staticmethod
    def apply_validity_end_date_filter(query, validity_end_date: datetime):
        if isinstance(validity_end_date, str):
            validity_end_date = datetime.fromisoformat(validity_end_date.replace('Z', '+00:00'))

        query = query.where(
            SearchSeaFclFreightRateCard.validity_end_date <= validity_end_date
        )
        return query

    @staticmethod
    def apply_validity_start_date_filter(query, validity_start_date: datetime | str):
        if isinstance(validity_start_date, str):
            validity_start_date = datetime.fromisoformat(validity_start_date.replace('Z', '+00:00'))

        query = query.where(
            SearchSeaFclFreightRateCard.validity_start_date >= validity_start_date
        )
        return query

    @staticmethod
    def apply_min_fcl_per_container_price_filter(query, min_fcl_per_container_price: float):
        query = query.join(SearchSeaFclFreightRateCard.sea_fcl_freight_services).where(
            SearchSeaFclFreightService.total_amount >= min_fcl_per_container_price
        )
        return query

    @staticmethod
    def apply_max_fcl_per_container_price_filter(query, max_fcl_per_container_price: float):
        query = query.join(SearchSeaFclFreightRateCard.sea_fcl_freight_services).where(
            SearchSeaFclFreightService.total_amount <= max_fcl_per_container_price
        )

    @staticmethod
    def apply_operator_id_filter(query, operator_ids: list[str] | str):
        if not isinstance(operator_ids, list):
            operator_ids = [operator_ids]

        query = query.join(SearchSeaFclFreightRateCard.sea_fcl_freight_services).where(
            SearchSeaFclFreightService.operator_id.in_(operator_ids)
        )
        return query

    @staticmethod
    def apply_included_services_filter(query, included_services: list[str] | str):
        if not isinstance(included_services, list):
            included_services = [included_services]

        query = query.join(SearchSeaFclFreightRateCard.sea_fcl_freight_services).where(
            SearchSeaFclFreightService.included_services.op("&&")(included_services)
        )
        return query
