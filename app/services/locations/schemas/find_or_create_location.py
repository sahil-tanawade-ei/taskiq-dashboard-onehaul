from typing import Annotated

from pydantic import Field

from app.extensions.base_schema import BaseSchema


class TenantLocationMappingDto(BaseSchema):
    utility_location_id: int
    tenant_location_id: int


class FindOrCreateLocationRequestDto(BaseSchema):
    tenant_id: int
    utility_location_ids: Annotated[list[int], Field(alias="location_ids")]


class FindOrCreateTenantLocationResponseDto(BaseSchema):
    locations: list[TenantLocationMappingDto]
