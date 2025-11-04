from loguru import logger
from starlette.requests import Request
from utility_app.services.containers.commands.search_typesense_containers import (
    SearchTypesenseContainers,
)
from utility_app.services.containers.schemas.search_typesense_containers import (
    SearchTypeSenseContainersFilters,
    SearchTypeSenseContainersRequest,
)

from app.services.containers.commands.list_tenant_containers import ListTenantContainers
from app.services.containers.container_api_router import ContainerApiRouter
from app.services.containers.schemas.list_tenant_containers import (
    AllowedFilterFields,
    ListTenantContainersRequestDto,
    ListTenantContainersResponseDto,
    TypesensePagination,
)

router = ContainerApiRouter()


@router.post("/list_tenant_containers", response_model=ListTenantContainersResponseDto)
async def list_tenant_containers(request: Request, request_dto: ListTenantContainersRequestDto):
    db_session = request.state.db_session
    request_dto_rename = request_dto.model_copy(deep=True)
    request_filter_keys = list(request_dto_rename.filters.to_dict(exclude_unset=True).keys()) if request_dto_rename.filters else []
    typesense_filter_keys = list(SearchTypeSenseContainersFilters.model_fields.keys())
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
                    if k in SearchTypeSenseContainersFilters.model_fields
                }
            payload.pop("sort_by", None)
            payload.pop("sort_order", None)
            ts_req = SearchTypeSenseContainersRequest.model_validate(payload)
            ts_resp = SearchTypesenseContainers(ts_req).run()
            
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
                    utility_container_id=ids if len(ids) > 1 else ids[0]
                )
                if user_set_sort:
                    request_dto_rename.sort_by = request_dto.sort_by
                    request_dto_rename.sort_order = request_dto.sort_order
                request_dto = request_dto_rename

        except Exception as e:
            logger.error(f"Typesense search failed — falling back to DB-only list. Error: {e}")
   
    command = ListTenantContainers(request_dto=request_dto, db_session=db_session)
    return await command.run()
