from loguru import logger
from starlette.requests import Request
from utility_app.services.currencies.commands.search_typesense_currencies import (
    SearchTypesenseCurrencies,
)
from utility_app.services.currencies.schemas.search_typesense_currencies import (
    SearchTypeSenseCurrenciesFilters,
    SearchTypeSenseCurrenciesRequest,
)

from app.services.currencies.commands.list_tenant_currencies import ListTenantCurrencies
from app.services.currencies.currency_api_router import CurrencyApiRouter
from app.services.currencies.schemas.list_tenant_currencies import (
    AllowedFilterFields,
    ListTenantCurrenciesRequestDto,
    ListTenantCurrenciesResponseDto,
    TypesensePagination,
)

router = CurrencyApiRouter()


@router.post("/list_tenant_currencies", response_model=ListTenantCurrenciesResponseDto)
async def list_tenant_currencies(request: Request, request_dto: ListTenantCurrenciesRequestDto):
    db_session = request.state.db_session
    request_dto_rename = request_dto.model_copy(deep=True)
    request_filter_keys = list(request_dto_rename.filters.to_dict(exclude_unset=True).keys()) if request_dto_rename.filters else []
    typesense_filter_keys = list(SearchTypeSenseCurrenciesFilters.model_fields.keys())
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
                    if k in SearchTypeSenseCurrenciesFilters.model_fields
                }
            payload.pop("sort_by", None)
            payload.pop("sort_order", None)
            ts_req = SearchTypeSenseCurrenciesRequest.model_validate(payload)
            ts_resp = SearchTypesenseCurrencies(ts_req).run()
                        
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
                    utility_currency_id=ids if len(ids) > 1 else ids[0]
                )
                if user_set_sort:
                    request_dto_rename.sort_by = request_dto.sort_by
                    request_dto_rename.sort_order = request_dto.sort_order
                request_dto = request_dto_rename
        except Exception as e:
            logger.error(f"Typesense search failed — falling back to DB-only list. Error: {e}")
   
    command = ListTenantCurrencies(request_dto=request_dto, db_session=db_session)
    return await command.run()
