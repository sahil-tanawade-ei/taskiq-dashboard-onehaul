from .search_haulage_fcl_freight_service_schema import (
    SearchHaulageFclFreightServiceCreate,
    SearchHaulageFclFreightServiceRead,
)


class CreateSearchHaulageFreightServiceRequest(SearchHaulageFclFreightServiceCreate):
    pass


class CreateSearchHaulageFreightServiceResponse(SearchHaulageFclFreightServiceRead):
    id: int
