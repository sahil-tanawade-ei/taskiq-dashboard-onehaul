from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import (
    SearchPortAndTerminalServiceCreate,
    SearchPortAndTerminalServiceRead,
)


class CreateSearchPortAndTerminalServiceRequest(SearchPortAndTerminalServiceCreate):
        primary_service_id: int | None = None


class CreateSearchPortAndTerminalServiceResponse(SearchPortAndTerminalServiceRead):
    id: int

