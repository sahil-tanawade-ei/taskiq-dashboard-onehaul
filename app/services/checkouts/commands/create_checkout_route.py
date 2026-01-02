from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_route_repository import CheckoutRouteRepository
from app.services.checkouts.schemas.checkout_route import CheckoutRouteCreate
from app.services.checkouts.schemas.create_checkout_route import (
    CreateCheckoutRouteRequest,
    CreateCheckoutRouteResponse,
)


class CreateCheckoutRoute(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CreateCheckoutRouteRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_route_repo = CheckoutRouteRepository(db_session=db_session)

    async def execute(self) -> CreateCheckoutRouteResponse:
        create_dto = CheckoutRouteCreate.model_validate(self.request_dto)

        created_route = await self.checkout_route_repo.create(create_dto=create_dto)

        return CreateCheckoutRouteResponse(
            checkout_route_id=created_route.id
        )
