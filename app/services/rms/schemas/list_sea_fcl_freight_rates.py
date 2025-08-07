from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema
from app.services.rms.schemas.sea_fcl_freight_rate import SeaFclFreightRateRead, ListSeaFclFreightRateRead


class DirectFilterFields(BaseSchema):
    id: int | list[int] | None = None
    state: SeaFclFreightRateState | list[SeaFclFreightRateState] | None = None


class IndirectFilterFields(BaseSchema):
    search_query: str | None = None


class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class ListSeaFclFreightRateRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None


class ListSeaFclFreightRateResponse(BaseListResponseDto):
    data: list[ListSeaFclFreightRateRead] = []
