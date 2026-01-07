from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from utility_app.constants.enums.charge_code_enums import CommonChargeCodes
from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.checkout_enums import CheckoutServiceChargeState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.create_checkout_service_charge import (
    CreateCheckoutServiceCharge,
)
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
from app.services.checkouts.repositories.checkout_service_charge_repository import (
    CheckoutServiceChargeRepository,
)
from app.services.checkouts.schemas.add_charges_to_checkout import (
    AddChargesToCheckoutRequest,
    AddChargesToCheckoutResponse,
    RequestServiceCharge,
)
from app.services.checkouts.schemas.create_checkout_service_charge import (
    CreateCheckoutServiceChargeRequest,
)


class AddChargesToCheckout(AsyncBaseCommand):
    SERVICE_MAP = {
        ServiceType.SEA_FCL_FREIGHT.value: CheckoutSeaFclFreightService,
        ServiceType.HAULAGE_FREIGHT.value: CheckoutHaulageFclFreightService,
        ServiceType.DOCUMENTS_AND_ADMIN.value: CheckoutDocumentAndAdminService,
        ServiceType.PORT_AND_TERMINAL.value: CheckoutPortAndTerminalService,
    }

    def __init__(self, db_session: AsyncSession, request_dto: AddChargesToCheckoutRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_repo = CheckoutRepository(db_session=db_session)
        self.checkout_service_repo = CheckoutServiceChargeRepository(db_session=db_session)

    async def execute(self) -> AddChargesToCheckoutResponse:
        checkout = await self.checkout_repo.find_by("reference_id", self.request_dto.reference_id)

        if not checkout:
            raise AppValidationError(
                details={"reference_id": "Checkout with the given reference ID does not exist."}
            )

        if checkout.is_expired() or checkout.is_shared:
            raise AppValidationError(
                details={"checkout": "Cannot modify an expired or shared checkout."}
            )

        await self._validate_duplicate_charges(checkout.id)

        for charge in self._get_request_charges():
            quantity = await self._get_charge_quantity(checkout, charge)

            create_dto = CreateCheckoutServiceChargeRequest(
                checkout_id=checkout.id,
                service_type=charge.service_type,
                service_id=charge.service_id,
                charge_code=charge.charge_code,
                includes_charge_codes=charge.includes_charge_codes,
                currency=charge.currency,
                unit=charge.unit,
                quantity=quantity,
                demand_margin=charge.price,
                demand_margin_currency=charge.currency,
                is_deletable=True,
            )

            await CreateCheckoutServiceCharge(db_session=self.db_session, request_dto=create_dto).run()

        return AddChargesToCheckoutResponse(
            success=True,
            message="Charges added to checkout successfully."
        )

    async def _validate_duplicate_charges(self, checkout_id: str):
        for charge in self._get_request_charges():
            existing = await self.checkout_service_repo.find_multiples(
                filters={
                    "checkout_id": checkout_id,
                    "service_type": charge.service_type,
                    "service_id": charge.service_id,
                    "charge_code": charge.charge_code,
                    "state": CheckoutServiceChargeState.ACTIVE.value,
                }
            )
            if existing:
                raise AppValidationError(
                    details={
                        "charges": [
                            f"Charge with service_type {charge.service_type} "
                            f"and charge_code {charge.charge_code} already exists."
                        ]
                    }
                )

    async def _get_charge_quantity(self, checkout, charge: RequestServiceCharge) -> int:
        if charge.unit in CommonChargeCodes._value2member_map_:
            return 1

        service = await self._find_service(checkout, charge.service_type, charge.service_id)
        return getattr(service, "container_count", 1)

    async def _find_service(self, checkout, service_type: str, service_id: int):
        model = self.SERVICE_MAP.get(service_type)

        if not model:
            raise AppValidationError(details={"service_type": f"Unsupported service type: {service_type}"})

        query = select(model).where(model.checkout_id == checkout.id, model.id == service_id)
        result = await self.checkout_repo.execute_query(query, single_result=True)

        if not result:
            raise AppValidationError(
                details={"service_id": f"Service {service_id} not found for this checkout."}
            )

        return result

    def _get_request_charges(self):
        units = [charge.unit for charge in self.request_dto.charges]

        if not any(unit in CommonChargeCodes._value2member_map_ for unit in units):
            return self.request_dto.charges
        else:
            return [self.request_dto.charges[0]]
