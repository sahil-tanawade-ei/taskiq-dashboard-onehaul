from loguru import logger
from starlette.requests import Request
from utility_app.services.commodities.commands.search_typesense_commodities import (
    SearchTypesenseCommodities,
)
from utility_app.services.commodities.schemas.search_typesense_commodities import (
    SearchTypeSenseCommoditiesFilters,
    SearchTypeSenseCommoditiesRequest,
)

from app.core.request_context import get_context_headers
from app.services.commodities.commands.list_tenant_commodities import ListTenantCommodities
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_tenant_commodities import (
    AllowedFilterFields,
    ListTenantCommoditiesRequestDto,
    ListTenantCommoditiesResponseDto,
    TypesensePagination,
)

router = CommodityApiRouter()


@router.post('/list_tenant_commodities', response_model=ListTenantCommoditiesResponseDto)
async def list_tenant_commodities(request: Request, request_dto: ListTenantCommoditiesRequestDto):
    context_headers = get_context_headers()
    tenant_entity = context_headers["x-tenant-entity"]
    oh_tenant = context_headers["x-tenant-oh-id"]
    request_dto_rename = request_dto.model_copy(deep=True)
    request_filter_keys = list(request_dto_rename.filters.to_dict(exclude_unset=True).keys()) if request_dto_rename.filters else []
    typesense_filter_keys = list(SearchTypeSenseCommoditiesFilters.model_fields.keys())
    if (
        (request_dto_rename.filters
        and all(key in typesense_filter_keys for key in request_filter_keys))
        or not request_dto_rename.filters
    ):
        try:
            payload = request_dto_rename.model_dump(
                exclude_none=True,
                exclude_unset=True
            )
            user_set_sort = ("sort_by" in payload) or ("sort_order" in payload)

            if "filters" in payload:
                payload["filters"] = {
                    k: v for k, v in payload["filters"].items()
                    if k in SearchTypeSenseCommoditiesFilters.model_fields
                }
            else:
                payload["filters"] = {}
            payload.pop("sort_by", None)
            payload.pop("sort_order", None)
            try:
                if tenant_entity is not None:
                    payload["filters"]["tenant_entity_id"] = int(tenant_entity)
            except Exception:
                payload["filters"]["tenant_entity_id"] = None

            try:
                if oh_tenant is not None:
                    payload["filters"]["oh_tenant_id"] = int(oh_tenant)
            except Exception:
                payload["filters"]["oh_tenant_id"] = None
            ts_req = SearchTypeSenseCommoditiesRequest.model_validate(payload)
            ts_resp = SearchTypesenseCommodities(ts_req).run()
            typesense_pagination = TypesensePagination(
                total_count=ts_resp.total_count,
                page=ts_resp.page,
                page_limit=ts_resp.page_limit,
                total_pages=ts_resp.total_pages,
            )
            
            request_dto_rename.typesense_pagination = typesense_pagination
            request_dto_rename.page = 1
            
            hits = ts_resp.data or []
            ids = [str(item["id"]) for item in hits if "id" in item and item["id"] is not None]
            if ids:
                request_dto_rename.filters = AllowedFilterFields(
                    id=ids if len(ids) > 1 else ids[0]
                )
                if user_set_sort:
                    request_dto_rename.sort_by = request_dto.sort_by
                    request_dto_rename.sort_order = request_dto.sort_order
                request_dto = request_dto_rename
        except Exception as e:
            logger.error(f"Typesense search failed — falling back to DB-only list. Error: {e}")
                      
    return await ListTenantCommodities(request_dto=request_dto, db_session=request.state.db_session).run()
        
