from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.db.transaction import transaction
from utility_app.extensions.base_command import BaseCommand
from utility_app.services.operators.repositories.operator_shipping_line_repository import (
    OperatorShippingLineRepository,
)
from utility_app.services.operators.schemas.create_operator_shipping_line import (
    CreateOperatorShippingLineRequest,
    CreateOperatorShippingLineResponse,
)
from utility_app.services.operators.schemas.operator_shipping_line import OperatorShippingLineCreate


class CreateTenantOperatorShippingLine(BaseCommand):
    def __init__(self, request_dto: CreateOperatorShippingLineRequest):
        self.request_dto = request_dto

    async def execute(self, db_session: AsyncSession) -> CreateOperatorShippingLineResponse:
        async with transaction(db_session):
            operator_create_data = self.request_dto.model_dump(exclude_none=True)
            operator_create_dto = OperatorShippingLineCreate.model_validate(operator_create_data)

            operator_repo = OperatorShippingLineRepository(db_session=db_session)
            operator = await operator_repo.create_operator(operator_create_dto)

            return CreateOperatorShippingLineResponse.model_validate(operator)
