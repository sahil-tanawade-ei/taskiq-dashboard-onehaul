from sqlalchemy import update
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.checkout_enums import CheckoutSeaFclFreightServiceCommodityState
from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.models.checkout_sea_fcl_freight_service_commodity import (
    CheckoutSeaFclFreightServiceCommodity,
)
from app.services.checkouts.models.sea_fcl_freight_checkout import SeaFclFreightCheckout
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import (
    CheckoutSeaFclFreightServiceCommodityCreate,
    CheckoutSeaFclFreightServiceCommodityRead,
)


class CheckoutSeaFclFreightServiceCommodityRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=CheckoutSeaFclFreightServiceCommodity)

    async def create(
            self, create_dto: CheckoutSeaFclFreightServiceCommodityCreate
    ) -> CheckoutSeaFclFreightServiceCommodityRead:
        try:
            commodity_mapping = CheckoutSeaFclFreightServiceCommodity(**create_dto.to_dict())

            commodity_mapping = await self.add_and_flush(commodity_mapping)

            return CheckoutSeaFclFreightServiceCommodityRead.model_validate(commodity_mapping)
        except SQLAlchemyError as e:
            raise AppValidationError(details={"error": "Database integrity error during creation."}) from e

    async def deactivate_all_checkout_commodities(
            self,
            checkout_instance: Checkout,
            sea_fcl_freight_instance: SeaFclFreightCheckout
    ) -> None:
        try:
            query = (
                update(CheckoutSeaFclFreightServiceCommodity)
                .where(
                    CheckoutSeaFclFreightServiceCommodity.checkout_id == checkout_instance.id,
                    CheckoutSeaFclFreightServiceCommodity.state == CheckoutSeaFclFreightServiceCommodityState.ACTIVE.value,
                    CheckoutSeaFclFreightServiceCommodity.sea_fcl_freight_checkout_id == sea_fcl_freight_instance.id,
                )
                .values(state=CheckoutSeaFclFreightServiceCommodityState.INACTIVE.value)
            )

            await self.db_session.execute(query)
            await self.db_session.flush()

        except SQLAlchemyError as e:
            raise AppValidationError(details={"error": f"Failed to deactivate commodities: {e!s}"}) from e
