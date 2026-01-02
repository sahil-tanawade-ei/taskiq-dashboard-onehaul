from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.constants.enums.charge_code_enums import CommonChargeCodes
from app.constants.enums.checkout_enums import CheckoutSeaFclFreightState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.models.checkout_document_and_admin_service import (
    CheckoutDocumentAndAdminService,
)
from app.services.checkouts.models.checkout_haulage_fcl_freight_service import (
    CheckoutHaulageFclFreightService,
)
from app.services.checkouts.models.checkout_port_and_terminal_service import (
    CheckoutPortAndTerminalService,
)
from app.services.checkouts.models.checkout_sea_fcl_freight_service import (
    CheckoutSeaFclFreightService,
)
from app.services.checkouts.repositories.checkout_repository import CheckoutRepository
from app.services.checkouts.repositories.checkout_sea_fcl_freight_service_repository import (
    CheckoutSeaFclFreightServiceRepository,
)
from app.services.checkouts.repositories.checkout_service_charge_repository import (
    CheckoutServiceChargeRepository,
)
from app.services.checkouts.schemas.checkout_service_charge import CheckoutServiceChargeUpdate
from app.services.checkouts.schemas.update_checkout_sea_fcl_freight_margin import (
    CheckoutDistributionStrategy,
    CheckoutMarginBehavior,
    UpdateCheckoutSeaFclFreightMarginRequest,
    UpdateCheckoutSeaFclFreightMarginResponse,
)
from app.utils.currency_conversion import get_converted_amount


class UpdateCheckoutSeaFclFreightMargin(AsyncBaseCommand):
    def __init__(self, reference_id: str, db_session: AsyncSession,
                 request_dto: UpdateCheckoutSeaFclFreightMarginRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.reference_id = reference_id
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.checkout_fcl_repo = CheckoutSeaFclFreightServiceRepository(db_session=db_session)
        self.service_charge_repo = CheckoutServiceChargeRepository(db_session=db_session)

    async def execute(self) -> UpdateCheckoutSeaFclFreightMarginResponse:
        checkout = await self._find_checkout()

        primary_services = await self._fetch_primary_services(checkout.id)

        eligible_charges = self._get_eligible_charges(primary_services)

        if not eligible_charges:
            return UpdateCheckoutSeaFclFreightMarginResponse(reference_id=self.reference_id)

        weight_metrics = await self._calculate_weight_metrics(eligible_charges)

        await self._apply_margins(eligible_charges, weight_metrics)

        return UpdateCheckoutSeaFclFreightMarginResponse(reference_id=self.reference_id)

    async def _find_checkout(self):
        checkout = await self.checkout_repo.find_by('reference_id', self.reference_id)
        if not checkout:
            raise AppValidationError(details={"reference_id": "Checkout not found."})
        return checkout

    async def _fetch_primary_services(self, checkout_id: int):
        query = select(CheckoutSeaFclFreightService).options(
            selectinload(CheckoutSeaFclFreightService.charges),
            selectinload(CheckoutSeaFclFreightService.haulage_fcl_freight_services).selectinload(
                CheckoutHaulageFclFreightService.charges),
            selectinload(CheckoutSeaFclFreightService.port_and_terminal_services).selectinload(
                CheckoutPortAndTerminalService.charges),
            selectinload(CheckoutSeaFclFreightService.document_and_admin_services).selectinload(
                CheckoutDocumentAndAdminService.charges)
        ).where(
            CheckoutSeaFclFreightService.checkout_id == checkout_id,
            CheckoutSeaFclFreightService.state == CheckoutSeaFclFreightState.ACTIVE.value
        )
        return await self.checkout_fcl_repo.execute_query(query)

    def _get_eligible_charges(self, primary_services):
        target_ids = set(self.request_dto.primary_service_ids or [])
        common_codes = {e.value for e in CommonChargeCodes}
        include_common = self.request_dto.common_charges_included
        eligible_charges = []

        for service in primary_services:
            if target_ids and service.id not in target_ids:
                continue

            for group in self._collect_charge_groups(service):
                for charge in group:
                    is_common = charge.charge_code in common_codes
                    if is_common and not include_common:
                        continue
                    eligible_charges.append(charge)

        return eligible_charges

    @staticmethod
    def _collect_charge_groups(service):
        return (
                [service.charges] +
                [s.charges for s in service.haulage_fcl_freight_services] +
                [s.charges for s in service.port_and_terminal_services] +
                [s.charges for s in service.document_and_admin_services]
        )

    async def _calculate_weight_metrics(self, charges):
        metrics = {"total_value": 0.0, "price_map": {}}

        for model in charges:
            converted_price = await get_converted_amount(
                self.db_session,
                amount=model.unit_price_pre_demand or 0.0,
                from_currency=model.currency,
                to_currency=self.request_dto.currency
            )

            total_item_price = converted_price * model.quantity

            metrics["total_value"] += total_item_price

            metrics["price_map"][model.id] = total_item_price
        return metrics

    async def _apply_margins(self, charges, metrics):
        for model in charges:
            if self._should_skip_margin(model):
                continue

            calculated_margin = self._calculate_distribution(model.id, len(charges), metrics)

            final_margin = await self._resolve_final_margin(model, calculated_margin)

            update_dto = CheckoutServiceChargeUpdate.model_validate({
                "demand_margin": final_margin,
                "demand_margin_currency": self.request_dto.currency
            })

            await self.service_charge_repo.update_charge(instance=model, update_data=update_dto)

    def _should_skip_margin(self, model):
        return (
                self.request_dto.margin_behavior == CheckoutMarginBehavior.SKIP_LINE_ITEM.value
                and model.demand_margin != 0
        )

    def _calculate_distribution(self, model_id, total_count, metrics):
        strategy = self.request_dto.distribution_strategy

        total_margin = self.request_dto.margin_value

        if strategy == CheckoutDistributionStrategy.LINE_ITEMS_WEIGHTED.value:
            weight = (
                    metrics["price_map"][model_id] / metrics["total_value"]) \
                if metrics["total_value"] > 0 else (1 / total_count)
            return total_margin * weight

        if strategy == CheckoutDistributionStrategy.LINE_ITEMS_EQUAL.value:
            return total_margin / total_count

        return total_margin

    async def _resolve_final_margin(self, model, calculated_margin):
        if self.request_dto.margin_behavior == CheckoutMarginBehavior.REPLACE_EXISTING_MARGIN.value:
            return calculated_margin

        existing_margin_converted = 0.0

        if model.demand_margin and model.demand_margin_currency:
            existing_margin_converted = await get_converted_amount(
                self.db_session,
                amount=model.demand_margin,
                from_currency=model.demand_margin_currency,
                to_currency=self.request_dto.currency
            )

        return existing_margin_converted + calculated_margin
