from .search_haulage_fcl_freight_service_schema import (
    SearchHaulageFclFreightServiceCreate,
    SearchHaulageFclFreightServiceRead,
)


class CreateSearchHaulageFreightServiceRequest(SearchHaulageFclFreightServiceCreate):
        primary_service_id: int | None = None


class CreateSearchHaulageFreightServiceResponse(SearchHaulageFclFreightServiceRead):
    id: int
