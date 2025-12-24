from datetime import datetime
from app.extensions.base_schema import BaseSchema
from app.constants.enums.search_enums import SearchState
from utility_app.constants.enums.global_enums import ServiceType
from app.constants.enums.search_enums import SearchType
from app.services.searches.schemas import SearchRead


class CreateSearchRequest(BaseSchema):
    organization_id: int
    organization_user_id: int
    primary_service: ServiceType
    services: list[ServiceType] | None = None
    search_type: SearchType  | None = None
    expired_at: datetime | None = None
    state: str | None = SearchState.ACTIVE
    created_by_user_id: int


class CreateSearchResponse(SearchRead):
    pass