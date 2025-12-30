from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import (
    SearchPortAndTerminalServiceUpdate,
    SearchPortAndTerminalServiceRead,
)


class UpdateSearchPortAndTerminalServiceRequest(SearchPortAndTerminalServiceUpdate):
    pass


class UpdateSearchPortAndTerminalServiceResponse(SearchPortAndTerminalServiceRead):
    pass

