from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.containers.commands.list_containers import ListContainers
from utility_app.services.containers.schemas.list_containers import ListContainersRequestDto

from app.constants.enums.global_enums import MaxPageLimit
from app.extensions.base_command import AsyncBaseCommand
from app.services.containers.commands.create_tenant_container import CreateTenantContainer
from app.services.containers.repositories.tenant_container_repository import (
    TenantContainerRepository,
)
from app.services.containers.schemas.create_tenant_container import CreateTenantContainerRequest
from app.services.containers.schemas.import_containers_from_utility import (
    ImportContainersFromUtilityResponse,
)


class ImportContainersFromUtility(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.tenant_container_repo = TenantContainerRepository(db_session)

    async def execute(self) -> ImportContainersFromUtilityResponse:
        existing_utility_container_ids = await self.tenant_container_repo.get_existing_utility_container_ids()

        utility_containers = await self._get_utility_containers(existing_utility_container_ids)

        return await self._import_utility_containers(utility_containers)

    @staticmethod
    async def _get_utility_containers(utility_container_ids: list[int]) -> list[dict[str, Any]]:
        list_container_dto = ListContainersRequestDto.model_validate(
            {
                "filters": {"except_ids": utility_container_ids},
                "page_limit": MaxPageLimit.MAX
            }
        )

        utility_containers = await ListContainers(request_dto=list_container_dto).run()
        utility_containers = utility_containers.to_dict()

        return utility_containers["data"] or []

    async def _import_utility_containers(self, containers: list[dict[str, Any]]) -> ImportContainersFromUtilityResponse:
        for container in containers:
            container["utility_container_id"] = container["id"]
            dto = CreateTenantContainerRequest.model_validate(container)
            await CreateTenantContainer(request_dto=dto, db_session=self.db_session).run()

        return ImportContainersFromUtilityResponse(
            success=True,
            message="Utility containers imported successfully.",
            imported_containers_count=len(containers)
        )
