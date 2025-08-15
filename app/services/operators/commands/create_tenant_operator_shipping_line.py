from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.db.transaction import transaction
from utility_app.extensions.base_command import BaseCommand

from app.extensions.base_command import AsyncBaseCommand
from app.services.operators.repositories.tenant_operator_shipping_line_repository import \
    TenantOperatorShippingLineRepository
from app.services.operators.schemas.create_tenant_operator_shipping_line import CreateTenantOperatorShippingLineRequest, \
    CreateTenantOperatorShippingLineResponse
from app.services.operators.schemas.tenant_operator_shipping_line import TenantOperatorShippingLineCreate


class CreateTenantOperatorShippingLine(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantOperatorShippingLineRequest, db_session: AsyncSession):
        self.request_dto = request_dto
        super().__init__(db_session=db_session)
        self.shipping_line_repo = TenantOperatorShippingLineRepository(db_session=db_session)

    async def execute(self) -> CreateTenantOperatorShippingLineResponse:
        create_dto = TenantOperatorShippingLineCreate.model_validate(self.request_dto)
        shipping_line = await self.shipping_line_repo.create_tenant_operator_shipping_line(create_dto=create_dto)

        return CreateTenantOperatorShippingLineResponse.model_validate(shipping_line)
