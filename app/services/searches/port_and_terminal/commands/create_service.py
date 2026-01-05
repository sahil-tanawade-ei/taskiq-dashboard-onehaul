from collections.abc import Mapping

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.port_and_terminal.repositories.search_port_and_terminal_service_repository import (
    SearchPortAndTerminalServiceRepository,
)
from app.services.searches.port_and_terminal.schemas.create_search_port_and_terminal_service_schema import (
    CreateSearchPortAndTerminalServiceRequest,
    CreateSearchPortAndTerminalServiceResponse,
)


class CreateSearchPortAndTerminalService(AsyncBaseCommand):
    """Command to create a SearchPortAndTerminalService."""

    def __init__(self, request_dto: CreateSearchPortAndTerminalServiceRequest | Mapping,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchPortAndTerminalServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSearchPortAndTerminalServiceResponse:
        create_dto = CreateSearchPortAndTerminalServiceRequest(**self.request_dto.to_dict())

        svc = await self.repo.create_service(create_dto)

        return CreateSearchPortAndTerminalServiceResponse.model_validate(svc)
