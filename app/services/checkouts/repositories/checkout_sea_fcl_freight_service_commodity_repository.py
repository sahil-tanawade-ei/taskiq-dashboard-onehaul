from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.models.checkout_sea_fcl_freight_service_commodity import \
    CheckoutSeaFclFreightServiceCommodity
from app.services.checkouts.schemas.checkout_sea_fcl_freight_service_commodity import \
    CheckoutSeaFclFreightServiceCommodityCreate, CheckoutSeaFclFreightServiceCommodityRead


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
            raise AppValidationError(details={"error": str(e)}) from e
