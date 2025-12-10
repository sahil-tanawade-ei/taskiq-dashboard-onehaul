from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.commodities.commands.list_commodities import ListCommodities
from utility_app.services.commodities.schemas.list_commodities import ListCommoditiesRequestDto

from app.constants.enums.global_enums import MaxPageLimit
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.commands.create_tenant_commodity import CreateTenantCommodity
from app.services.commodities.repositories.tenant_commodity_repository import (
    TenantCommodityRepository,
)
from app.services.commodities.schemas.create_tenant_commodity import CreateTenantCommodityRequest
from app.services.commodities.schemas.import_commodities_from_utility import (
    ImportCommoditiesFromUtilityResponse,
)


class ImportCommoditiesFromUtility(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.tenant_commodity_repo = TenantCommodityRepository(db_session)

    async def execute(self) -> ImportCommoditiesFromUtilityResponse:
        existing_utility_commodity_ids = await self.tenant_commodity_repo.get_existing_utility_commodity_ids()

        utility_commodities = await self._get_utility_commodities(existing_utility_commodity_ids)

        return await self._import_utility_commodities(utility_commodities)

    @staticmethod
    async def _get_utility_commodities(utility_commodity_ids: list[int]) -> list[dict[str, Any]]:
        list_commodity_dto = ListCommoditiesRequestDto.model_validate(
            {
                "filters": {"except_ids": utility_commodity_ids},
                "page_limit": MaxPageLimit.MAX
            }
        )

        utility_commodities = await ListCommodities(request_dto=list_commodity_dto).run()
        utility_commodities = utility_commodities.to_dict()

        return utility_commodities["data"] or []

    async def _import_utility_commodities(self,
                                          commodities: list[dict[str, Any]]) -> ImportCommoditiesFromUtilityResponse:
        for commodity in commodities:
            commodity["id"] = commodity["id"]
            commodity["utility_commodity_id"] = commodity["id"]
            dto = CreateTenantCommodityRequest.model_validate(commodity)
            await CreateTenantCommodity(request_dto=dto, db_session=self.db_session).run()

        return ImportCommoditiesFromUtilityResponse(
            success=True,
            message="Utility Commodities imported successfully.",
            imported_commodities_count=len(commodities)
        )
