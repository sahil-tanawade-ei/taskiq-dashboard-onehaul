from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.extensions.base_schema import BaseSchema, BaseListRequestDto, BaseListResponseDto
from app.services.rms.schemas.sea_fcl_freight_rate import SeaFclFreightRateRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    state: SeaFclFreightRateState | list[SeaFclFreightRateState] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListSeaFclFreightRateRequestDto(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListSeaFclFreightRateResponseDto(BaseListResponseDto):
    data: list[SeaFclFreightRateRead] = []
