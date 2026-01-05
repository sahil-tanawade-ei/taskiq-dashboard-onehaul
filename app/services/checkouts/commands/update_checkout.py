from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_commodity_repository import (
    CheckoutSeaFclFreightServiceCommodityRepository,
)
from app.services.checkouts.repositories.sea_fcl_freight_checkout_repository import (
    SeaFclFreightCheckoutRepository,
)
from app.services.checkouts.schemas.sea_fcl_freight_checkout import SeaFclFreightCheckoutUpdate
from app.services.checkouts.schemas.update_checkout import (
    UpdateCheckoutRequest,
    UpdateCheckoutResponse,
)


class UpdateCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.sea_fcl_checkout_repo = SeaFclFreightCheckoutRepository(db_session=db_session)
        self.commodity_repo = CheckoutSeaFclFreightServiceCommodityRepository(db_session=db_session)

    async def execute(self) -> UpdateCheckoutResponse:
        checkout = await self.checkout_repo.find_by("reference_id", self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout with given reference_id does not exist."})

        if checkout.is_expired():
            raise AppValidationError(
                details={"reference_id": "An expired checkout cannot be updated."}
            )

        await self._update_sea_fcl_freight_attributes(checkout)

        update_dto = UpdateCheckoutRequest.model_validate(self.request_dto)

        updated_checkout = await self.checkout_repo.update_checkout(instance=checkout, update_dto=update_dto)

        return UpdateCheckoutResponse(reference_id=str(updated_checkout.reference_id))

    async def _update_sea_fcl_freight_attributes(self, checkout):
        if not self.request_dto.sea_fcl_freight_attribute:
            return

        sea_fcl_freight_checkout = await self.sea_fcl_checkout_repo.find_by_id(self.request_dto.service_checkout_id)

        if not sea_fcl_freight_checkout:
            raise AppValidationError(
                details={"service_checkout_id": "Sea FCL Freight Checkout with given ID does not exist."})

        sea_fcl_update_dto = SeaFclFreightCheckoutUpdate.model_validate(
            self.request_dto.sea_fcl_freight_attribute
        )

        await self.sea_fcl_checkout_repo.update_sea_fcl_freight_checkout(
            instance=sea_fcl_freight_checkout,
            update_dto=sea_fcl_update_dto
        )

        sea_fcl_attribute = self.request_dto.sea_fcl_freight_attribute

        await self._update_container_commodity_mapping(
            checkout=checkout,
            sea_fcl_checkout=sea_fcl_freight_checkout,
            sea_fcl_attribute=sea_fcl_attribute
        )

    async def _update_container_commodity_mapping(self, checkout, sea_fcl_checkout, sea_fcl_attribute):
        await self.commodity_repo.deactivate_all_checkout_commodities(
            checkout_instance=checkout, sea_fcl_freight_instance=sea_fcl_checkout
        )

        for commodity_mapping in sea_fcl_attribute.container_commodity_mappings:
            create_commodity_dto = commodity_mapping.model_copy(
                update={
                    'checkout_id': checkout.id,
                    'sea_fcl_freight_checkout_id': sea_fcl_checkout.id
                }
            )
            await self.commodity_repo.create(create_dto=create_commodity_dto)
