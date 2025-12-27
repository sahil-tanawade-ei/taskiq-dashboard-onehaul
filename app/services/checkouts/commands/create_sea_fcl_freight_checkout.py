from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import (
    CheckoutType,
    CheckoutSourceType,
    CheckoutExpireAt,
    CheckoutRouteServiceScope,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand

from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.checkout_route_repository import (
    CheckoutRouteRepository,
)

from app.services.checkouts.schemas.checkout import CheckoutCreate, CheckoutRead
from app.services.checkouts.schemas.create_checkout_route import (
    CreateCheckoutRouteRequest,
)
from app.services.checkouts.schemas.create_checkout_service_charge import (
    CreateCheckoutServiceChargeRequest,
)
from app.services.checkouts.schemas.create_checkout_sea_fcl_freight_service import (
    CreateCheckoutSeaFclFreightServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_haulage_fcl_freight_service import (
    CreateCheckoutHaulageFclFreightServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_port_and_terminal_service import (
    CreateCheckoutPortAndTerminalServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_document_and_admin_service import (
    CreateCheckoutDocumentAndAdminServiceRequest,
)
from app.services.checkouts.schemas.create_sea_fcl_freight_checkout import (
    CreateSeaFCLFreightCheckoutRequest,
    CreateSeaFclFreightCheckoutResponse,
)

from app.services.checkouts.commands.create_checkout_sea_fcl_freight_service import (
    CreateCheckoutSeaFclFreightService,
)
from app.services.checkouts.commands.create_checkout_haulage_fcl_freight_service import (
    CreateCheckoutHaulageFclFreightService,
)
from app.services.checkouts.commands.create_checkout_port_and_terminal_service import (
    CreateCheckoutPortAndTerminalService,
)
from app.services.checkouts.commands.create_checkout_document_and_admin_service import (
    CreateCheckoutDocumentAndAdminService,
)

from app.services.searches.document_and_admin.models.search_document_and_admin_service import (
    SearchDocumentAndAdminService,
)
from app.services.searches.haulage_fcl_freight.models.search_haulage_fcl_freight_service import (
    SearchHaulageFclFreightService,
)
from app.services.searches.port_and_terminal.models.search_port_and_terminal_service import (
    SearchPortAndTerminalService,
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import (
    SearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)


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
        self.checkout_route_repo = CheckoutRouteRepository(db_session=db_session)
        self.current_entity_id = 1

    async def execute(self) -> CreateSeaFclFreightCheckoutResponse:
        rate_card = await self._fetch_rate_card(self.request_dto.rate_card_id)

        if not rate_card:
            raise AppValidationError(details={"rate_card_id": "Rate card not found"})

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

        return await self.fcl_rate_card_repo.execute_query(stmt, single_result=True)

    async def _create_checkout(self, rate_card):
        checkout = await self.checkout_repo.create(
            CheckoutCreate.model_validate(
                {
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
                    "expire_at": datetime.now(timezone.utc)
                                 + timedelta(days=CheckoutExpireAt.expire_at_in_days.value),
                }
            )
        )

        await self._create_sea_fcl_freight_services(checkout, rate_card)
        await self._create_haulage_fcl_freight_services(checkout, rate_card)
        await self._create_port_and_terminal_services(checkout, rate_card)
        await self._create_document_and_admin_services(checkout, rate_card)

        await self._create_checkout_routes(checkout, rate_card)

        return checkout

    async def _create_sea_fcl_freight_services(self, checkout: CheckoutRead, rate_card):
        requirement = rate_card.requirement

        for service in rate_card.sea_fcl_freight_services:
            charges = [
                CreateCheckoutServiceChargeRequest.model_validate(
                    {**charge.to_dict(), "checkout_id": checkout.id}
                )
                for charge in service.charges
            ]

            container_count = next(
                c["containers_count"]
                for c in requirement.containers_attributes
                if c["container_size"] == service.container_size
            )

            dto = CreateCheckoutSeaFclFreightServiceRequest.model_validate(
                {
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
                    "charges": charges,
                }
            )

            await CreateCheckoutSeaFclFreightService(self.db_session, dto).run()

    async def _create_haulage_fcl_freight_services(self, checkout: CheckoutRead, rate_card):
        for sea_service in rate_card.sea_fcl_freight_services:
            for service in sea_service.haulage_freight_services:
                charges = [
                    CreateCheckoutServiceChargeRequest.model_validate(
                        {**charge.to_dict(), "checkout_id": checkout.id}
                    )
                    for charge in service.charges
                ]

                dto = CreateCheckoutHaulageFclFreightServiceRequest.model_validate(
                    {
                        "checkout_id": checkout.id,
                        "origin_location_id": service.origin_location_id,
                        "destination_location_id": service.destination_location_id,
                        "operator_id": service.operator_id,
                        "service_provider_id": service.service_provider_id,
                        "is_primary": False,
                        "charges": charges,
                    }
                )

                await CreateCheckoutHaulageFclFreightService(self.db_session, dto).run()

    async def _create_port_and_terminal_services(self, checkout: CheckoutRead, rate_card):
        for sea_service in rate_card.sea_fcl_freight_services:
            for service in sea_service.port_and_terminal_services:
                charges = [
                    CreateCheckoutServiceChargeRequest.model_validate(
                        {**charge.to_dict(), "checkout_id": checkout.id}
                    )
                    for charge in service.charges
                ]

                dto = CreateCheckoutPortAndTerminalServiceRequest.model_validate(
                    {
                        "checkout_id": checkout.id,
                        "location_id": service.location_id,
                        "operator_id": service.operator_id,
                        "service_provider_id": service.service_provider_id,
                        "charges": charges,
                    }
                )

                await CreateCheckoutPortAndTerminalService(self.db_session, dto).run()

    async def _create_document_and_admin_services(self, checkout: CheckoutRead, rate_card):
        for sea_service in rate_card.sea_fcl_freight_services:
            for service in sea_service.document_and_admin_services:
                charges = [
                    CreateCheckoutServiceChargeRequest.model_validate(
                        {**charge.to_dict(), "checkout_id": checkout.id}
                    )
                    for charge in service.charges
                ]

                dto = CreateCheckoutDocumentAndAdminServiceRequest.model_validate(
                    {
                        "checkout_id": checkout.id,
                        "location_id": service.location_id,
                        "operator_id": service.operator_id,
                        "service_provider_id": service.service_provider_id,
                        "charges": charges,
                    }
                )

                await CreateCheckoutDocumentAndAdminService(self.db_session, dto).run()

    async def _create_checkout_routes(self, checkout: CheckoutRead, rate_card):
        for sea_service in rate_card.sea_fcl_freight_services:
            await self.checkout_route_repo.create(
                CreateCheckoutRouteRequest.model_validate(
                    {
                        "checkout_id": checkout.id,
                        "origin_location_id": sea_service.origin_location_id,
                        "destination_location_id": sea_service.destination_location_id,
                        "service_scope": CheckoutRouteServiceScope.ROUTE,
                        "service_id": sea_service.id,
                        "service_type": ServiceType.SEA_FCL_FREIGHT,
                    }
                )
            )

            for haulage in sea_service.haulage_freight_services:
                await self.checkout_route_repo.create(
                    CreateCheckoutRouteRequest.model_validate(
                        {
                            "checkout_id": checkout.id,
                            "origin_location_id": haulage.origin_location_id,
                            "destination_location_id": haulage.destination_location_id,
                            "service_scope": CheckoutRouteServiceScope.ROUTE,
                            "service_id": haulage.id,
                            "service_type": ServiceType.HAULAGE_FREIGHT,
                            "primary_service_id": sea_service.id,
                            "primary_service_type": ServiceType.SEA_FCL_FREIGHT,
                        }
                    )
                )

            for port in sea_service.port_and_terminal_services:
                await self.checkout_route_repo.create(
                    CreateCheckoutRouteRequest.model_validate(
                        {
                            "checkout_id": checkout.id,
                            "origin_location_id": port.location_id,
                            "service_scope": CheckoutRouteServiceScope.POINT,
                            "service_id": port.id,
                            "service_type": ServiceType.PORT_AND_TERMINAL,
                            "primary_service_id": sea_service.id,
                            "primary_service_type": ServiceType.SEA_FCL_FREIGHT,
                        }
                    )
                )

            for doc in sea_service.document_and_admin_services:
                await self.checkout_route_repo.create(
                    CreateCheckoutRouteRequest.model_validate(
                        {
                            "checkout_id": checkout.id,
                            "origin_location_id": doc.location_id,
                            "service_scope": CheckoutRouteServiceScope.POINT,
                            "service_id": doc.id,
                            "service_type": ServiceType.DOCUMENTS_AND_ADMIN,
                            "primary_service_id": sea_service.id,
                            "primary_service_type": ServiceType.SEA_FCL_FREIGHT,
                        }
                    )
                )
