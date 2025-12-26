from sqlalchemy.exc import SQLAlchemyError

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_one_assist import (
    SearchSeaFclFreightOneAssist,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_one_assist import (
    SearchSeaFclFreightOneAssistCreate,
    SearchSeaFclFreightOneAssistRead,
    SearchSeaFclFreightOneAssistUpdate,
)


class SearchSeaFclFreightOneAssistRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=SearchSeaFclFreightOneAssist)

    async def create_search_sea_fcl_freight_one_assist(
            self, dto: SearchSeaFclFreightOneAssistCreate
    ) -> SearchSeaFclFreightOneAssistRead:
        try:
            one_assist = SearchSeaFclFreightOneAssist(**dto.to_dict())
            one_assist = await self.add_and_flush(one_assist)
            return SearchSeaFclFreightOneAssistRead.model_validate(one_assist)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to create SearchSeaFclFreightOneAssist",
                details={"error": str(e)},
            ) from e

    async def update_search_sea_fcl_freight_one_assist(
            self, dto: SearchSeaFclFreightOneAssistUpdate
    ):
        try:
            one_assist = await self.find_by_id(dto.id)

            update_data = dto.to_dict()
            for key, value in update_data.items():
                setattr(one_assist, key, value)

            await self.update_and_flush(one_assist)
            return one_assist
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                message="Failed to update SearchSeaFclFreightOneAssist",
                details={"error": str(e)},
            ) from e
