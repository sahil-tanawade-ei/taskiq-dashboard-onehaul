from attr.filters import exclude
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightService
from app.services.checkouts.schemas.checkout_haulage_fcl_freight_service import CheckoutHaulageFclFreightServiceCreate, \
    CheckoutHaulageFclFreightServiceRead


class CheckoutHaulageFclFreightServiceRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutHaulageFclFreightService)

    async def create(
            self, create_dto: CheckoutHaulageFclFreightServiceCreate
    ) -> CheckoutHaulageFclFreightServiceRead:
        try:
            haulage_fcl_freight_service = CheckoutHaulageFclFreightService(**create_dto.to_dict(exclude=['charges']))

            await self.add_and_flush(haulage_fcl_freight_service)
            return CheckoutHaulageFclFreightServiceRead.model_validate(haulage_fcl_freight_service)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
