from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_route import CheckoutRoute
from app.services.checkouts.schemas.checkout_route import CheckoutRouteCreate, CheckoutRouteRead


class CheckoutRouteRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, model=CheckoutRoute)

    async def create(self, create_dto: CheckoutRouteCreate) -> CheckoutRouteRead:
        try:
            checkout_route = CheckoutRoute(**create_dto.to_dict())
            checkout_route = await self.add_and_flush(checkout_route)
            return CheckoutRouteRead.model_validate(checkout_route)
        except SQLAlchemyError as e:
            raise AppDatabaseError(details={"error": str(e)}) from e
