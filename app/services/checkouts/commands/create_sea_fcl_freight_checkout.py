from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from starlette.requests import Request
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import (
    CheckoutExpireAt,
    CheckoutRouteServiceScope,
    CheckoutSourceType,
    CheckoutType,
)
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.list_tenant_charge_codes import ListTenantChargeCodes
from app.services.charge_codes.schemas.list_tenant_charge_codes import (
    ListTenantChargeCodesRequestDto,
)
from app.services.checkouts.commands.create_checkout_document_and_admin_service import (
    CreateCheckoutDocumentAndAdminService,
)
from app.services.checkouts.commands.create_checkout_haulage_fcl_freight_service import (
    CreateCheckoutHaulageFclFreightService,
)
from app.services.checkouts.commands.create_checkout_port_and_terminal_service import (
    CreateCheckoutPortAndTerminalService,
)
from app.services.checkouts.commands.create_checkout_route import CreateCheckoutRoute
from app.services.checkouts.commands.create_checkout_sea_fcl_freight_service import (
    CreateCheckoutSeaFclFreightService,
)
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.sea_fcl_freight_checkout_repository import (
    SeaFclFreightCheckoutRepository,
)
from app.services.checkouts.schemas.checkout import CheckoutCreate, CheckoutRead
from app.services.checkouts.schemas.create_checkout_document_and_admin_service import (
    CreateCheckoutDocumentAndAdminServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_haulage_fcl_freight_service import (
    CreateCheckoutHaulageFclFreightServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_port_and_terminal_service import (
    CreateCheckoutPortAndTerminalServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_route import CreateCheckoutRouteRequest
from app.services.checkouts.schemas.create_checkout_sea_fcl_freight_service import (
    CreateCheckoutSeaFclFreightServiceRequest,
)
from app.services.checkouts.schemas.create_checkout_service_charge import (
    CreateCheckoutServiceChargeRequest,
)
from app.services.checkouts.schemas.create_sea_fcl_freight_checkout import (
    CreateSeaFCLFreightCheckoutRequest,
    CreateSeaFclFreightCheckoutResponse,
)
from app.services.checkouts.schemas.sea_fcl_freight_checkout import (
    SeaFclFreightCheckoutCreate,
    SeaFclFreightCheckoutRead,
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
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_rate_cards import (
    SearchSeaFclFreightRateCard,
)
from app.services.searches.search_sea_fcl_freight.models.search_sea_fcl_freight_service import (
    SearchSeaFclFreightService,
)
from app.services.searches.search_sea_fcl_freight.repositories.search_sea_fcl_freight_rate_card_repository import (
    SearchSeaFclFreightRateCardRepository,
)
from app.utils.currency_conversion import get_converted_amount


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
        self.sea_fcl_checkout_repo = SeaFclFreightCheckoutRepository(db_session=db_session)
        self.current_entity_id = 1

    async def execute(self) -> CreateSeaFclFreightCheckoutResponse:
        rate_card = await self._fetch_rate_card(self.request_dto.rate_card_id)

        if not rate_card:
            raise AppValidationError(details={"rate_card_id": "Rate card not found"})

        checkout = await self._create_checkout(rate_card)
        sea_fcl_checkout = await self._create_sea_fcl_freight_checkout(checkout=checkout)
        return CreateSeaFclFreightCheckoutResponse(
            checkout_id=checkout.id, reference_id=str(checkout.reference_id), service_checkout_id=sea_fcl_checkout.id
        )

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
                .selectinload(SearchSeaFclFreightService.haulage_fcl_freight_services)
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
                    "source_type": CheckoutSourceType.SEA_FCL_RATE_CARD,
                    "checkout_type": CheckoutType.SINGLE.value,
                    "origin_location_id": rate_card.requirement.origin_location_id,
                    "destination_location_id": rate_card.requirement.destination_location_id,
                    "commodity_id": rate_card.requirement.commodity_id,
                    "primary_service": ServiceType.SEA_FCL_FREIGHT.value,
                    "transit_time_days": rate_card.transit_time or 0,
                    "expire_at": datetime.now(timezone.utc)
                                 + timedelta(hours=CheckoutExpireAt.expire_at_in_hours.value),
                }
            )
        )

        await self._create_services(checkout, rate_card)
        return checkout

    async def _create_sea_fcl_freight_checkout(self, checkout) -> SeaFclFreightCheckoutRead:
        create_dto = SeaFclFreightCheckoutCreate.model_validate({"checkout_id": checkout.id})
        return await self.sea_fcl_checkout_repo.create(create_dto=create_dto)

    async def _create_services(self, checkout: CheckoutRead, rate_card):
        await self._create_sea_fcl_freight_services(checkout, rate_card)

    async def _create_sea_fcl_freight_services(self, checkout: CheckoutRead, rate_card):
        for service in rate_card.sea_fcl_freight_services:
            dto = CreateCheckoutSeaFclFreightServiceRequest.model_validate(
                {
                    "checkout_id": checkout.id,
                    "container_type": service.container_type,
                    "container_count": service.containers_count,
                    "container_size": service.container_size,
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
                    "charges": await self._build_charges(service.charges, checkout.id),
                    "cargo_weight": rate_card.requirement.cargo_weight,
                }
            )

            primary_service = await CreateCheckoutSeaFclFreightService(self.db_session, dto).run()
            await self._create_haulage_fcl_freight_services(checkout, rate_card, primary_service, service)
            await self._create_port_and_terminal_services(checkout, rate_card, primary_service, service)
            await self._create_document_and_admin_services(checkout, rate_card, primary_service, service)

            await self._create_route(
                checkout, service, CheckoutRouteServiceScope.ROUTE, primary_service.id,
                ServiceType.SEA_FCL_FREIGHT, rate_card
            )

    async def _create_haulage_fcl_freight_services(
            self, checkout: CheckoutRead, rate_card, primary_service, sea_service
    ):
        for service in sea_service.haulage_fcl_freight_services:
            dto = CreateCheckoutHaulageFclFreightServiceRequest.model_validate(
                {
                    "checkout_id": checkout.id,
                    "origin_location_id": service.origin_location_id,
                    "destination_location_id": service.destination_location_id,
                    "container_type": service.container_type,
                    "container_count": service.containers_count,
                    "container_size": service.container_size,
                    "operator_id": service.operator_id,
                    "service_provider_id": service.service_provider_id,
                    "is_primary": False,
                    "transportation_mode": service.transportation_mode,
                    "transportation_leg": service.transportation_leg,
                    "trip_type": service.trip_type,
                    "primary_service_id": primary_service.id,
                    "primary_service_type": ServiceType.SEA_FCL_FREIGHT,
                    "applicability": service.applicability,
                    "charges": await self._build_charges(service.charges, checkout.id),
                    "included_in_primary_service": service.included_in_primary_service,
                }
            )

            haulage_service = await CreateCheckoutHaulageFclFreightService(self.db_session, dto).run()

            await self._create_route(
                checkout, service, CheckoutRouteServiceScope.ROUTE, haulage_service.id,
                ServiceType.HAULAGE_FREIGHT, rate_card, primary_service.id, ServiceType.SEA_FCL_FREIGHT
            )

    async def _create_port_and_terminal_services(self, checkout: CheckoutRead, rate_card, primary_service, sea_service):
        for service in sea_service.port_and_terminal_services:
            dto = CreateCheckoutPortAndTerminalServiceRequest.model_validate(
                {
                    "checkout_id": checkout.id,
                    "location_id": service.location_id,
                    "container_type": service.container_type,
                    "container_count": service.containers_count,
                    "container_size": service.container_size,
                    "operator_id": service.operator_id,
                    "service_provider_id": service.service_provider_id,
                    "is_primary": False,
                    "primary_service_id": primary_service.id,
                    "primary_service_type": ServiceType.SEA_FCL_FREIGHT,
                    "applicability": service.applicability,
                    "charges": await self._build_charges(service.charges, checkout.id),
                    "included_in_primary_service": service.included_in_primary_service,
                }
            )

            port_and_terminal_service = await CreateCheckoutPortAndTerminalService(self.db_session, dto).run()

            await self._create_route(
                checkout, service, CheckoutRouteServiceScope.POINT, port_and_terminal_service.id,
                ServiceType.PORT_AND_TERMINAL, rate_card, primary_service.id, ServiceType.SEA_FCL_FREIGHT
            )

    async def _create_document_and_admin_services(
            self, checkout: CheckoutRead, rate_card, primary_service, sea_service
    ):
        for service in sea_service.document_and_admin_services:
            dto = CreateCheckoutDocumentAndAdminServiceRequest.model_validate(
                {
                    "checkout_id": checkout.id,
                    "location_id": service.location_id,
                    "container_type": service.container_type,
                    "container_count": service.containers_count,
                    "container_size": service.container_size,
                    "operator_id": service.operator_id,
                    "service_provider_id": service.service_provider_id,
                    "is_primary": False,
                    "primary_service_id": primary_service.id,
                    "primary_service_type": ServiceType.SEA_FCL_FREIGHT,
                    "applicability": service.applicability,
                    "charges": await self._build_charges(service.charges, checkout.id),
                    "included_in_primary_service": service.included_in_primary_service,
                }
            )

            document_and_admin = await CreateCheckoutDocumentAndAdminService(self.db_session, dto).run()

            await self._create_route(
                checkout, service, CheckoutRouteServiceScope.POINT, document_and_admin.id,
                ServiceType.DOCUMENTS_AND_ADMIN, rate_card, primary_service.id, ServiceType.SEA_FCL_FREIGHT
            )

    async def _build_charges(self, charges, checkout_id: int):
        charge_ids = {
            cid
            for charge in charges
            for cid in (charge.included_charge_ids or [])
        }

        charge_id_code_mappings = {}
        if charge_ids:
            request_dto = ListTenantChargeCodesRequestDto.model_validate({
                "filters": {"id": list(charge_ids)},
                "page": 1,
                "page_limit": len(charge_ids)
            })

            tenant_charges = await ListTenantChargeCodes(db_session=self.db_session, request_dto=request_dto).run()

            charge_id_code_mappings = {tc.id: tc.code for tc in tenant_charges.data}

        return [
            CreateCheckoutServiceChargeRequest.model_validate({
                "checkout_id": checkout_id,
                "charge_code": charge.charge_code,
                "includes_charge_codes": [
                    charge_id_code_mappings[cid]
                    for cid in (charge.included_charge_ids or [])
                    if cid in charge_id_code_mappings
                ],
                "currency": charge.buy_price_currency,
                "unit": charge.unit,
                "buy_price": charge.buy_price,
                "quantity": charge.quantity,
                "base_margin": charge.base_margin,
                "base_margin_currency": charge.base_margin_currency,
                "general_margin": charge.general_margin,
                "general_margin_currency": charge.general_margin_currency,
                "unit_price_pre_demand": await get_converted_amount(
                    db_session=self.db_session,
                    amount=charge.unit_price,
                    from_currency="USD",
                    to_currency=charge.buy_price_currency,
                )
            })
            for charge in charges
        ]

    async def _create_route(
            self, checkout, rate_service, scope, service_id, service_type,
            rate_card, primary_service_id=None, primary_service_type=None
    ):
        origin_location_id = getattr(rate_service, "origin_location_id", None)
        destination_location_id = getattr(rate_service, "destination_location_id", None)

        origin_location_id = origin_location_id or getattr(rate_service, "location_id", None)

        route_dto = CreateCheckoutRouteRequest.model_validate(
            {
                "checkout_id": checkout.id,
                "origin_location_id": origin_location_id,
                "destination_location_id": destination_location_id,
                "service_scope": scope,
                "service_id": service_id,
                "service_type": service_type,
                "primary_service_id": primary_service_id,
                "primary_service_type": primary_service_type,
                "sequence": self._get_service_sequence(rate_card, rate_service.id, service_type),
            }
        )

        await CreateCheckoutRoute(db_session=self.db_session, request_dto=route_dto).run()

    @staticmethod
    def _get_service_sequence(rate_card, rate_service_id, service_type) -> int:
        for route in rate_card.routes:
            if route.service_id == rate_service_id and route.service_type == service_type:
                return route.sequence
        return 0
