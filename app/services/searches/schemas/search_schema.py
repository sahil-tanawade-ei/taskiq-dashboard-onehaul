from datetime import datetime

from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.search_enums import SearchState
from app.extensions.base_schema import BaseSchema


class BaseSearch(BaseSchema):
    organization_id: int
    organization_user_id: int
    organization_persona_id: int
    primary_service: ServiceType
    services: list[ServiceType] | None = None
    search_type: str | None = None
    expired_at: datetime | None = None
    created_by_user_id: int


class SearchCreate(BaseSearch):
    state: SearchState = SearchState.ACTIVE


class SearchRead(BaseSearch):
    id: int
    state: SearchState
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SearchUpdate(BaseSchema):
    primary_service: ServiceType | None = None
    services: list[ServiceType] | None = None
    search_type: str | None = None
    expired_at: datetime | None = None
    state: str | None = None
