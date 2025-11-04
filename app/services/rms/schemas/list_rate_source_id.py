from utility_app.constants.enums.global_enums import ServiceType

from app.extensions.base_schema import BaseListRequestDto, BaseListResponseDto, BaseSchema


class DirectFilterFields(BaseSchema):
    rate_source_id: int | None = None
    primary_service: ServiceType | None = None

class IndirectFilterFields(BaseSchema):
    pass    

class AllFilterFields(DirectFilterFields, IndirectFilterFields):
    pass

class ListRateSourceIDRequest(BaseListRequestDto):
    filters: AllFilterFields | None = None
    
class ListRateSourceIDRead(BaseSchema):
    rate_source_id : str | None = None

class ListRateSourceIDResponse(BaseListResponseDto):
    data: list[ListRateSourceIDRead] | None = None
