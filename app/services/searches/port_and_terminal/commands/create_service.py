from collections.abc import Mapping

from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.port_and_terminal.repositories.search_port_and_terminal_service_repository import (
    SearchPortAndTerminalChargesServiceRepository,
)
from app.services.searches.port_and_terminal.schemas.create_search_port_and_terminal_service_schema import (
    CreateSearchPortAndTerminalChargesServiceRequest,
    CreateSearchPortAndTerminalChargesServiceResponse,
)


class CreateSearchPortAndTerminalChargesService(AsyncBaseCommand):
    """Command to create a SearchPortAndTerminalChargesService."""

    def __init__(self, request_dto: CreateSearchPortAndTerminalChargesServiceRequest | Mapping,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchPortAndTerminalChargesServiceRepository(db_session=db_session)

    async def execute(self) -> CreateSearchPortAndTerminalChargesServiceResponse:
        create_dto = CreateSearchPortAndTerminalChargesServiceRequest(**self.request_dto.to_dict())

        svc = await self.repo.create_service(create_dto)

        return CreateSearchPortAndTerminalChargesServiceResponse.model_validate(svc)
