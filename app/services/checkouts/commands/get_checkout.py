from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from utility_app.constants.enums.global_enums import ServiceType

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.get_sea_fcl_freight_checkout import (
    GetSeaFclFreightCheckout,
)
from app.services.checkouts.models.checkout import Checkout
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.checkout import CheckoutReadWithOrganization
from app.services.checkouts.schemas.get_checkout import (
    GetCheckoutRequest,
    GetCheckoutResponse, ResponseSourceDetails,
)
from app.services.checkouts.schemas.get_sea_fcl_freight_checkout import (
    GetSeaFclFreightCheckoutRequest,
)
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import OrganizationUserWithUserRead
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)


class GetCheckout(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: GetCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)

    async def execute(self) -> GetCheckoutResponse:
        query = select(Checkout).where(
            Checkout.reference_id == self.request_dto.reference_id
        ).options(
            selectinload(Checkout.organization),
            selectinload(Checkout.organization_user)
            .selectinload(OrganizationUser.user),
        )

        checkout = await self.checkout_repo.execute_query(query)

        checkout = checkout[0] if checkout else None

        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout not found"})

        command_cls, request_cls = self._resolve_service(checkout.primary_service)

        service_details = await command_cls(
            db_session=self.db_session, request_dto=request_cls(
                checkout_id=checkout.id, service_checkout_id=self.request_dto.service_checkout_id
            )
        ).run()

        return GetCheckoutResponse.model_validate(
            {
                **CheckoutReadWithOrganization.model_validate(checkout).to_dict(),
                "service_details": service_details,
                "organization_user": OrganizationUserWithUserRead.model_validate(
                    checkout.organization_user).to_dict(),
                "source_details": await self._get_source_details(checkout),
                "is_expired": checkout.is_expired(),
            }
        )

    async def _get_source_details(self, checkout: Checkout) -> ResponseSourceDetails:
        service_repo_cls = self._service_repository_map(ServiceType(checkout.primary_service))
        service_repo = service_repo_cls(db_session=self.db_session)

        rate_card = await service_repo.find_by_id(checkout.source_id)

        if not rate_card:
            raise AppValidationError(
                details={"source_id": "Source rate card not found"}
            )

        return ResponseSourceDetails.model_validate(rate_card)

    @classmethod
    def _resolve_service(cls, service_type: ServiceType):
        service_command_map = {
            ServiceType.SEA_FCL_FREIGHT: (
                GetSeaFclFreightCheckout,
                GetSeaFclFreightCheckoutRequest,
            )
        }

        try:
            return service_command_map[service_type]
        except KeyError:
            raise AppValidationError(
                details={
                    "primary_service": f"Unsupported service type: {service_type}"
                }
            )

    @classmethod
    def _service_repository_map(cls, service_type: ServiceType):
        service_repository_map = {
            ServiceType.SEA_FCL_FREIGHT: SearchSeaFclFreightRateCardRepository,
        }

        try:
            return service_repository_map[service_type]
        except KeyError:
            raise AppValidationError(
                details={
                    "primary_service": f"Unsupported service type for repository: {service_type}"
                }
            )
