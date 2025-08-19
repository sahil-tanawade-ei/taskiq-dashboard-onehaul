from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.operators.commands.list_operators import ListOperators
from utility_app.services.operators.schemas.list_operators import ListOperatorsRequestDto

from app.constants.enums.global_enums import MaxPageLimit
from app.extensions.base_command import AsyncBaseCommand
from app.services.operators.commands.create_tenant_operator import CreateTenantOperator
from app.services.operators.commands.create_tenant_operator_shipping_line import (
    CreateTenantOperatorShippingLine,
)
from app.services.operators.repositories.tenant_operator_repository import TenantOperatorRepository
from app.services.operators.schemas.create_tenant_operator import CreateTenantOperatorRequest
from app.services.operators.schemas.create_tenant_operator_shipping_line import (
    CreateTenantOperatorShippingLineRequest,
)
from app.services.operators.schemas.import_operators_from_utility import (
    ImportOperatorsFromUtilityResponse,
)


class ImportOperatorsFromUtility(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.tenant_operator_repo = TenantOperatorRepository(db_session)

    async def execute(self) -> ImportOperatorsFromUtilityResponse:
        existing_utility_operator_ids = await self.tenant_operator_repo.get_existing_utility_operator_ids()

        utility_operators = await self._get_utility_operators(existing_utility_operator_ids)

        return await self._import_utility_operators(utility_operators)

    @staticmethod
    async def _get_utility_operators(utility_operator_ids: list[int]) -> list[dict[str, Any]]:
        list_operator_dto = ListOperatorsRequestDto.model_validate(
            {
                "filters": {
                    "except_ids": utility_operator_ids},
                "page_limit": MaxPageLimit.MAX
            }
        )

        utility_operators = await ListOperators(request_dto=list_operator_dto).run()
        utility_operators = utility_operators.to_dict()

        return utility_operators["data"] or []

    async def _import_utility_operators(self, operators: list[dict[str, Any]]) -> ImportOperatorsFromUtilityResponse:
        for operator in operators:
            operator["utility_operator_id"] = operator["id"]
            dto = CreateTenantOperatorRequest.model_validate(operator)
            tenant_operator = await CreateTenantOperator(
                request_dto=dto, db_session=self.db_session
            ).run()

            shipping_line = operator.get("shipping_line")

            if shipping_line:
                shipping_line = shipping_line[0]
                shipping_line['operator_id'] = tenant_operator.id
                shipping_line['utility_operator_shipping_line_id'] = shipping_line.get('id')
            dto = CreateTenantOperatorShippingLineRequest.model_validate(shipping_line)

            await CreateTenantOperatorShippingLine(request_dto=dto, db_session=self.db_session).run()

        return ImportOperatorsFromUtilityResponse(
            success=True,
            message="Utility operators imported successfully.",
            imported_operators_count=len(operators)
        )
