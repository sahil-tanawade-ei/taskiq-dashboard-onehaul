from .search_service_charge_schema import (
    SearchServicesChargeCreate,
    SearchServicesChargeRead,
)


class CreateSearchServicesChargeRequest(SearchServicesChargeCreate):
    pass


class CreateSearchServicesChargeResponse(SearchServicesChargeRead):
    id: int
    service_id: int
