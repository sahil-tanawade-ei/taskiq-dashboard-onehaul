from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_requirement import (
    SearchSeaFclFreightRequirement,
)
from app.services.searches.search_sea_fcl_freight.schemas.search_sea_fcl_freight_requirement_schema import (
    SearchSeaFclFreightRequirementCreate,
    SearchSeaFclFreightRequirementUpdate,
)


class SearchSeaFclFreightRequirementRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=SearchSeaFclFreightRequirement)
        self.db_session = db_session

    async def create_requirement(self, payload: SearchSeaFclFreightRequirementCreate) -> SearchSeaFclFreightRequirement:
        try:
            requirement = SearchSeaFclFreightRequirement(**payload.to_dict(mode="python"))
            await self.add_and_flush(requirement)
            return requirement
        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while creating requirement: {e!s}") from e
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during requirement creation: {e!s}") from e

    async def update_requirement(self, requirement_id: int, payload: SearchSeaFclFreightRequirementUpdate) -> SearchSeaFclFreightRequirement:
        try:
            requirement = await self.find_by_id(requirement_id)
            if requirement is None:
                raise AppDatabaseError(f"SearchSeaFclFreightRequirement with id {requirement_id} not found")

            update_data = payload.model_dump() if hasattr(payload, 'model_dump') else payload.dict()
            update_data.pop('id', None)
            for key, value in update_data.items():
                if value is not None:
                    setattr(requirement, key, value)

            await self.update_and_flush(requirement)
            return requirement

        except SQLAlchemyError as e:
            raise AppDatabaseError(f"Database error occurred while updating requirement: {e!s}") from e
        except AppDatabaseError:
            raise
        except Exception as e:
            raise AppDatabaseError(f"Unexpected error during requirement update: {e!s}") from e

