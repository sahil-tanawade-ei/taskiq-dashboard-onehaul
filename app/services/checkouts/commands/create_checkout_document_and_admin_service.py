from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_command import AsyncBaseCommand
from app.extensions.base_repository import BaseRepository
from app.services.checkouts.commands.create_checkout_service_charge import CreateCheckoutServiceCharge
from app.services.checkouts.repositories.checkout_document_and_admin_service_repository import \
    CheckoutDocumentAndAdminServiceRepository
from app.services.checkouts.schemas.checkout_document_and_admin_service import CheckoutDocumentAndAdminServiceCreate
from app.services.checkouts.schemas.create_checkout_document_and_admin_service import \
    CreateCheckoutDocumentAndAdminServiceRequest, CreateCheckoutDocumentAndAdminServiceResponse


class CreateCheckoutDocumentAndAdminService(AsyncBaseCommand):
    def __init__(
            self,
            db_session: AsyncSession,
            request_dto: CreateCheckoutDocumentAndAdminServiceRequest
    ):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.checkout_document_and_admin_service_repo = (
            CheckoutDocumentAndAdminServiceRepository(db_session=db_session))

    async def execute(self) -> CreateCheckoutDocumentAndAdminServiceResponse:
        create_dto = CheckoutDocumentAndAdminServiceCreate.model_validate(self.request_dto)

        created_service = await self.checkout_document_and_admin_service_repo.create(create_dto=create_dto)

        for charge_dto in self.request_dto.charges:
            charge_dto.service_id = created_service.id
            charge_dto.service_type = ServiceType.DOCUMENTS_AND_ADMIN.value
            await CreateCheckoutServiceCharge(db_session=self.db_session, request_dto=charge_dto).run()

        return CreateCheckoutDocumentAndAdminServiceResponse(
            id=created_service.id
        )
