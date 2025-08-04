from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.operators.repositories.tenant_operator_repository import TenantOperatorRepository
from app.services.operators.schemas.create_tenant_operator import (
    CreateTenantOperatorRequest,
    CreateTenantOperatorResponse,
)
from app.services.operators.schemas.tenant_operator import TenantOperatorCreate


class CreateTenantOperator(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantOperatorRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_operator_repo = TenantOperatorRepository(db_session=db_session)

    async def execute(self) -> CreateTenantOperatorResponse:
        tenant_operator_create_dto = TenantOperatorCreate.model_validate(
            self.request_dto.to_dict()
        )

        tenant_operator = await self.tenant_operator_repo.create_tenant_operator(
            dto=tenant_operator_create_dto
        )

        return CreateTenantOperatorResponse.model_validate(tenant_operator)
