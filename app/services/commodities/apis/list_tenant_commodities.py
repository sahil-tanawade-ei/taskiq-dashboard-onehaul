from starlette.requests import Request
from loguru import logger
from app.services.commodities.commands.list_tenant_commodities import ListTenantCommodities
from app.services.commodities.commodity_api_router import CommodityApiRouter
from app.services.commodities.schemas.list_tenant_commodities import (
    ListTenantCommoditiesRequestDto,
    ListTenantCommoditiesResponseDto,
    AllowedFilterFields
)
from utility_app.services.commodities.commands.search_typesense_commodities import (
    SearchTypesenseCommodities
)
from utility_app.services.commodities.schemas.search_typesense_commodities import (
    SearchTypeSenseCommoditiesRequest
)

router = CommodityApiRouter()


@router.post('/list_tenant_commodities', response_model=ListTenantCommoditiesResponseDto)
async def list_tenant_commodities(request: Request, request_dto: ListTenantCommoditiesRequestDto):
    request_dto_rename = request_dto.model_copy(deep=True)
    typesense_keys = {'search_query', 'chapter', 'heading', 'sub_heading'}
    filter_keys = (
        set(request_dto_rename.filters.model_dump(exclude_unset=True, exclude_none=True).keys())
        if request_dto_rename.filters
        else set()
    )   
    if request_dto_rename.filters and filter_keys.issubset(typesense_keys)  and (request_dto_rename.filters.chapter or request_dto_rename.filters.heading or request_dto_rename.filters.sub_heading):
        try:
            payload = request_dto_rename.model_dump(
                exclude_none=True,
                include={
                    "page": ...,
                    "page_limit": ...,
                    "filters": typesense_keys,
                },
            )
            ts_req = SearchTypeSenseCommoditiesRequest.model_validate(payload)
            ts_resp = SearchTypesenseCommodities(ts_req).run()
            hits = ts_resp.data or []
            ids = [str(item["id"]) for item in hits if "id" in item and item["id"] is not None]
            if ids:
                request_dto_rename.filters = AllowedFilterFields(
                    utility_commodity_id=ids if len(ids) > 1 else ids[0]
                )
                request_dto = request_dto_rename
        except Exception as e:
            logger.error("Typesense search failed — falling back to DB-only list. Error: %s", e)
            
    return await ListTenantCommodities(request_dto=request_dto, db_session=request.state.db_session).run()
