from utility_app.constants.enums.global_enums import ServiceType

from app.constants.enums.container_enums import TenantContainerState
from app.extensions.base_schema import BaseSchema


class BaseTenantContainer(BaseSchema):
    name: str
    container_size: str
    container_type: str
    description: str | None = None
    cargo_type: str
    iso_code: str
    iso_code_group: str
    common_short_codes: str | None = None
    internal_length_in_meters: float | None = None
    internal_width_in_meters: float | None = None
    internal_height_in_meters: float | None = None
    cubic_capacity_in_cubic_meters: float | None = None
    tare_weight_in_kgs: float | None = None
    payload_capacity_in_kgs: float | None = None
    applicable_services: list[ServiceType] | None = None
    image_url: str | None = None
    default_short_code: str | None = None
    utility_container_id: int | list[int] | None = None


class TenantContainerCreate(BaseTenantContainer):
    state: TenantContainerState = TenantContainerState.ACTIVE
    utility_container_id: int | None = None


class TenantContainerRead(BaseTenantContainer):
    id: int
    state: TenantContainerState


class TenantContainerReadSummary(BaseSchema):
    id: int
    name: str
    container_size: str
    container_type: str
    iso_code: str
    default_short_code: str | None = None
