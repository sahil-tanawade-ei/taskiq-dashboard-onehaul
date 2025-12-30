from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.port_and_terminal.repositories.search_port_and_terminal_service_repository import (
    SearchPortAndTerminalServiceRepository,
)
from app.services.searches.port_and_terminal.schemas.update_search_port_and_terminal_service_schema import (
    UpdateSearchPortAndTerminalServiceRequest,
    UpdateSearchPortAndTerminalServiceResponse,
)


class UpdateSearchPortAndTerminalService(AsyncBaseCommand):
    """Update command for SearchPortAndTerminalService."""

    def __init__(self, request_dto: UpdateSearchPortAndTerminalServiceRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.repo = SearchPortAndTerminalServiceRepository(db_session=db_session)

    async def execute(self) -> UpdateSearchPortAndTerminalServiceResponse:
        update_payload = (
            self.request_dto.model_dump()
            if hasattr(self.request_dto, "model_dump")
            else self.request_dto.dict()
        )

        update_dto = UpdateSearchPortAndTerminalServiceRequest.model_validate(update_payload)

        # repo expects id to be provided separately
        service = await self.repo.update_service(update_dto.id, update_dto)

        return UpdateSearchPortAndTerminalServiceResponse.model_validate(service)

