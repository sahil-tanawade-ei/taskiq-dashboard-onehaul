from datetime import timezone, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutType, CheckoutSourceType, CheckoutExpireAt
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.schemas.checkout import CheckoutCreate, CheckoutRead
from app.services.checkouts.schemas.create_checkout_sea_fcl_freight_service import \
    CreateCheckoutSeaFclFreightServiceRequest
from app.services.checkouts.schemas.create_sea_fcl_freight_checkout import (
    CreateSeaFCLFreightCheckoutRequest,
    CreateSeaFclFreightCheckoutResponse,
)
from app.services.searches.document_and_admin.models.search_document_and_admin_service import \
    SearchDocumentAndAdminService
from app.services.searches.haulage_fcl_freight.models.search_haulage_fcl_freight_service import \
    SearchHaulageFclFreightService
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import SearchPortAndTerminalService
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import \
    SearchSeaFclFreightService
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import \
    SearchSeaFclFreightRateCardRepository


class CreateSeaFclFreightCheckout(AsyncBaseCommand):
    def __init__(
            self,
            db_session: AsyncSession,
            request_dto: CreateSeaFCLFreightCheckoutRequest,
            request: Request | None = None,
    ):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.request = request
        self.fcl_rate_card_repo = SearchSeaFclFreightRateCardRepository(db_session=db_session)
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.current_entity_id = 1

    async def execute(self) -> CreateSeaFclFreightCheckoutResponse:
        rate_card = await self._fetch_rate_card(self.request_dto.rate_card_id
                                                )

        if rate_card is None:
            raise AppValidationError(details={"rate_card_id": "Rate card not found."})

        checkout = await self._create_checkout(rate_card)

        return CreateSeaFclFreightCheckoutResponse(checkout_id=checkout.id)

    async def _fetch_rate_card(self, rate_card_id: int):
        stmt = (
            select(SearchSeaFclFreightRateCard)
            .where(SearchSeaFclFreightRateCard.id == rate_card_id)
            .options(
                selectinload(SearchSeaFclFreightRateCard.requirement),
                selectinload(SearchSeaFclFreightRateCard.search),
                selectinload(SearchSeaFclFreightRateCard.routes),

                selectinload(SearchSeaFclFreightRateCard.sea_fcl_freight_services)
                .selectinload(SearchSeaFclFreightService.charges),

                selectinload(SearchSeaFclFreightRateCard.sea_fcl_freight_services)
                .selectinload(SearchSeaFclFreightService.port_and_terminal_services)
                .selectinload(SearchPortAndTerminalService.charges),

                selectinload(SearchSeaFclFreightRateCard.sea_fcl_freight_services)
                .selectinload(SearchSeaFclFreightService.document_and_admin_services)
                .selectinload(SearchDocumentAndAdminService.charges),

                selectinload(SearchSeaFclFreightRateCard.sea_fcl_freight_services)
                .selectinload(SearchSeaFclFreightService.haulage_freight_services)
                .selectinload(SearchHaulageFclFreightService.charges),
            )
        )

        rate_card = await self.fcl_rate_card_repo.execute_query(stmt, single_result=True)

        return rate_card

    async def _create_checkout(self, rate_card):
        checkout_data = {
            "organization_id": rate_card.search.organization_id,
            "organization_persona_id": rate_card.search.organization_persona_id,
            "organization_user_id": rate_card.search.organization_user_id,
            "tenant_entity_id": self.current_entity_id,
            "source_id": rate_card.id,
            "source_type": CheckoutSourceType.SEARCH,
            "checkout_type": CheckoutType.SINGLE.value,
            "origin_location_id": rate_card.requirement.origin_location_id,
            "destination_location_id": rate_card.requirement.destination_location_id,
            "commodity_id": rate_card.requirement.commodity_id,
            "primary_service": ServiceType.SEA_FCL_FREIGHT.value,
            "transit_time_days": rate_card.transit_time or 0,
            "expire_at": datetime.now(timezone.utc) + timedelta(days=CheckoutExpireAt.expire_at_in_days.value),
        }

        create_dto = CheckoutCreate.model_validate(checkout_data)

        checkout = await self.checkout_repo.create(create_dto=create_dto)

        await self._create_sea_fcl_freight_services(checkout=checkout, rate_card=rate_card)

        await self._create_haulage_fcl_freight_services(checkout=checkout, rate_card=rate_card)

        await self._create_document_and_admin_services(checkout=checkout, rate_card=rate_card)

        await self._create_port_and_terminal_services(checkout=checkout, rate_card=rate_card)

        return checkout

    async def _create_sea_fcl_freight_services(self, checkout: CheckoutRead, rate_card):
        sea_fcl_freight_services = rate_card.sea_fcl_freight_services
        requirement = rate_card.requirement

        for service in sea_fcl_freight_services:
            charges = service.charges

            container_count = next(
                item['containers_count'] for item in requirement.containers_attributes
                if item['container_size'] == service.container_size
            )

            service_data = {
                "checkout_id": checkout.id,
                "container_type": requirement.container_type,
                "container_count": container_count,
                "commodity_id": checkout.commodity_id,
                "origin_location_id": service.origin_location_id,
                "destination_location_id": service.destination_location_id,
                "movement_type": service.movement_type,
                "movement_via_location_ids": service.movement_via_location_ids,
                "operator_id": service.operator_id,
                "service_provider_id": service.service_provider_id,
                "origin_free_days": service.origin_free_days,
                "destination_free_days": service.destination_free_days,
                "is_primary": True,
            }

            dto = CreateCheckoutSeaFclFreightServiceRequest.model_validate(service_data)

            return

    async def _create_haulage_fcl_freight_services(self, checkout: CheckoutRead, rate_card):
        # Implementation for creating haulage FCL freight services associated with the checkout
        pass

    async def _create_port_and_terminal_services(self, checkout: CheckoutRead, rate_card):
        # Implementation for creating port and terminal services associated with the checkout
        pass

    async def _create_document_and_admin_services(self, checkout: CheckoutRead, rate_card):
        # Implementation for creating document and admin services associated with the checkout
        pass
