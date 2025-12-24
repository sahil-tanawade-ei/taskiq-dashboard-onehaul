from app.services.searches.port_and_terminal.schemas.search_port_and_terminal_service_schema import (
    SearchPortAndTerminalChargesServiceCreate,
    SearchPortAndTerminalChargesServiceRead,
)


class CreateSearchPortAndTerminalChargesServiceRequest(SearchPortAndTerminalChargesServiceCreate):
    pass


class CreateSearchPortAndTerminalChargesServiceResponse(SearchPortAndTerminalChargesServiceRead):
    id: int

