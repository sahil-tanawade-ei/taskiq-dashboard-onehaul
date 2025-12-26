from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import (
    SearchPortAndTerminalServiceCreate,
    SearchPortAndTerminalServiceRead,
)


class CreateSearchPortAndTerminalServiceRequest(SearchPortAndTerminalServiceCreate):
    pass


class CreateSearchPortAndTerminalServiceResponse(SearchPortAndTerminalServiceRead):
    id: int

