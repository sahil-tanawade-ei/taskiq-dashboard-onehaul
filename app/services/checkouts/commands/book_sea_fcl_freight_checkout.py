from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.rms_enums import SeaFclFreightRateFreeDaysType
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.commands.get_checkout import GetCheckout
from app.services.checkouts.repositories.sea_fcl_freight_checkout_repository import (
    SeaFclFreightCheckoutRepository,
)
from app.services.checkouts.schemas.book_sea_fcl_freight_checkout import (
    BookSeaFclFreightCheckoutRequest,
    BookSeaFclFreightCheckoutResponse,
)
from app.services.checkouts.schemas.get_checkout import GetCheckoutRequest
from app.services.communications.commands.send_communication import SendCommunication
from app.services.communications.schemas.send_communication import SendCommunicationRequest
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.users.repositories.user_repository import UserRepository
from app.utils.novu_helper import get_novu_subscriber_id


class BookSeaFclFreightCheckout(AsyncBaseCommand):
    WORKFLOW_ID = "fcl-booking-request"

    def __init__(
            self,
            request: Request,
            db_session: AsyncSession,
            request_dto: BookSeaFclFreightCheckoutRequest,
            reference_id: str,
            service_checkout_id: int
    ):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.request = request
        self.current_tenant = request.state.current_tenant
        self.current_entity_id = request.state.current_tenant_entity_id
        self.reference_id = reference_id
        self.service_checkout_id = service_checkout_id
        self.tenant_entity_repo = TenantEntityRepository(db_session=db_session)
        self.user_repo = UserRepository(db_session=db_session)
        self.sea_fcl_checkout_repo = SeaFclFreightCheckoutRepository(db_session=db_session)

    async def execute(self) -> BookSeaFclFreightCheckoutResponse:
        get_checkout_request_dto = GetCheckoutRequest(reference_id=self.reference_id)
        checkout_data = await GetCheckout(db_session=self.db_session, request_dto=get_checkout_request_dto).run()

        await self._send_booking_request_email(checkout_data)

        await self.sea_fcl_checkout_repo.mark_as_booked(sea_fcl_freight_checkout_id=self.service_checkout_id)

        return BookSeaFclFreightCheckoutResponse(
            reference_id=self.reference_id,
            status="success"
        )

    async def _send_booking_request_email(self, checkout_data):
        current_entity = await self.tenant_entity_repo.find_by_id(int(self.current_entity_id))
        user = await self.user_repo.find_by("email", self.request_dto.mail_attributes.to_email)

        if not user:
            raise AppValidationError(details={"to_email": "User with the given email does not exist."})

        subscriber_id = get_novu_subscriber_id(
            oh_tenant_id=self.current_tenant.oh_tenant_id,
            user_reference_id=user.reference_id
        )

        communication_payload = self._build_payload(checkout_data, current_entity)

        communication_request_dto = SendCommunicationRequest.model_validate({
            "workflow_id": self.WORKFLOW_ID,
            "subscriber_id": subscriber_id,
            "payload": communication_payload,
            "cc": self.request_dto.mail_attributes.cc_emails,
            "bcc": self.request_dto.mail_attributes.bcc_emails,
        })

        await SendCommunication(request_dto=communication_request_dto).execute()

    def _build_payload(self, checkout_data, current_entity) -> dict:
        routes = checkout_data.service_details.routes

        origin_location = next(
            (r.origin_location for r in routes if r.origin_location.id == checkout_data.origin_location_id), None)
        destination_location = next((r.destination_location for r in routes if
                                     r.destination_location.id == checkout_data.destination_location_id), None)

        equipment_details = []
        grand_total_landed = 0.0

        additional_services = checkout_data.service_details.additional_services or {}
        if hasattr(additional_services, 'to_dict'):
            additional_services = additional_services.to_dict()

        for primary in checkout_data.service_details.primary_services:
            unit_freight_sum = sum(c.per_unit_price_in_checkout_currency for c in primary.charges)
            grand_total_landed += sum(c.total_price_in_checkout_currency for c in primary.charges)

            for services in additional_services.values():
                if not services:
                    continue
                for srv in services:
                    if srv.get("primary_service_id") == primary.id:
                        unit_freight_sum += sum(
                            c.get("per_unit_price_in_checkout_currency", 0) for c in srv.get("charges", []))
                        grand_total_landed += sum(
                            c.get("total_price_in_checkout_currency", 0) for c in srv.get("charges", []))

            equipment_details.append({
                "equipment_size": primary.container_size,
                "count": primary.container_count,
                "freight_per_container": f"{checkout_data.currency} {unit_freight_sum:.2f}",
                "origin_free_days": self._get_free_days_str(primary.origin_free_days),
                "destination_free_days": self._get_free_days_str(primary.destination_free_days),
            })

        preferred_sailing_date = checkout_data.service_details.latest_sea_fcl_freight_checkout.preferred_sailing_date.isoformat()
        source_details = checkout_data.source_details
        commodity = checkout_data.service_details.commodity
        operator = checkout_data.service_details.operator

        return {
            "email_subject": self.request_dto.mail_attributes.mail_subject,
            "booking_request_id": checkout_data.reference_id,
            "requested_sailing_date": preferred_sailing_date,
            "org_user": checkout_data.organization_user.get("name") if checkout_data.organization_user else "N/A",
            "org": checkout_data.organization.legal_name.strip() if checkout_data.organization else "N/A",
            "sales_agent": "Operations Team",
            "tenant_name": self.current_tenant.tenant_name,
            "tenant_logo": self.current_tenant.logo_url,
            "tenant_entity_name": current_entity.legal_name if current_entity else self.current_tenant.tenant_name,
            "tenant_entity_logo": None,
            "quotation": {
                "quote_id": f"Q-{checkout_data.serial_id}",
                "quote_validity": checkout_data.expire_at.date().isoformat(),
                "quote_type": checkout_data.checkout_type,

                "origin_leg": origin_location.name if origin_location else "N/A",
                "destination_leg": destination_location.name if destination_location else "N/A",
                "commodity": (
                    f"HS Code: {commodity.code}"
                    if getattr(commodity, "code", None)
                    else getattr(commodity, "description", "N/A")
                ),
                "operator": (
                    operator.abbreviation
                    if getattr(operator, "abbreviation", None)
                    else getattr(operator, "name", "N/A")
                ),
                "schedule_type": "standard",
                "equipment_details": equipment_details,
                "total_landed": f"{checkout_data.currency} {grand_total_landed:,.2f}",
                "rate_validity": source_details.validity_end_date.date().isoformat() if source_details.validity_end_date else "N/A",
                "rate_validity_basis": (
                    source_details.validity_basis.replace("_", " ").title()
                    if source_details.validity_basis
                    else "N/A"
                )
            },
            "links": {
                "view_quote_url": f"https://example.com/checkout/{checkout_data.reference_id}",
            },
            "notes": self.request_dto.mail_attributes.notes
        }

    @staticmethod
    def _get_free_days_str(free_days: dict) -> str:
        if not free_days:
            return "0"
        if free_days.get("type") == SeaFclFreightRateFreeDaysType.COMBINED.value:
            total_free_days = free_days.get("total_free_days") or 0
            return str(total_free_days)
        elif free_days.get("type") == SeaFclFreightRateFreeDaysType.SPLIT.value:
            detention = free_days.get("detention_free_days") or 0
            demurrage = free_days.get("demurrage_free_days") or 0
            return f"{detention} + {demurrage}"
        return "0"
