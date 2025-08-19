from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.operators.models.tenant_operator_shipping_line import TenantOperatorShippingLine
from app.services.operators.schemas.tenant_operator_shipping_line import (
    TenantOperatorShippingLineCreate,
    TenantOperatorShippingLineRead,
)


class TenantOperatorShippingLineRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session,
                         model=TenantOperatorShippingLine)  # Replace None with the actual model if needed

    async def create_tenant_operator_shipping_line(
            self, create_dto: TenantOperatorShippingLineCreate
    ) -> TenantOperatorShippingLineRead:
        create_data = create_dto.to_dict()
        tenant_operator_shipping_line = TenantOperatorShippingLine(**create_data)

        try:
            tenant_operator_shipping_line = await self.add_and_flush(tenant_operator_shipping_line)
            return TenantOperatorShippingLineRead.model_validate(tenant_operator_shipping_line)
        except Exception as e:
            raise Exception(f"Error creating tenant operator shipping line: {e!s}") from e
