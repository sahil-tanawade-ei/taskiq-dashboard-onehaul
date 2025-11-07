
from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    state: SeaFclFreightRateState = SeaFclFreightRateState.DRAFT
    rate_detail_id: str


class IndirectFilterFields(BaseSchema):
    pass

class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass


class FetchSeaFclSampleRatesRequest(BaseListRequestDto):
    page_limit: int = 10
    filters: AllFilterFields | None = None


class FetchSeaFclSampleRatesRead(BaseSchema):
    pass

class FetchSeaFclSampleRatesResponse(BaseListResponseDto):
    data: list | None = None
