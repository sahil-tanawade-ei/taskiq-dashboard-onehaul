from loguru import logger
from starlette.requests import Request
from utility_app.services.charge_codes.commands.search_typesense_chargecodes import (
    SearchTypesenseChargeCodes,
)
from utility_app.services.charge_codes.schemas.search_typesense_chargecodes import (
    SearchTypeSenseChargeCodesFilters,
    SearchTypeSenseChargeCodesRequest,
)

from app.constants.enums.global_enums import MaxPageLimit, PlatformModes
from app.core.request_context import get_context_headers
from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.list_tenant_charge_codes import ListTenantChargeCodes
from app.services.charge_codes.schemas.list_tenant_charge_codes import (
    AllowedFilterFields,
    ListTenantChargeCodesRequestDto,
    ListTenantChargeCodesResponseDto,
    TypesensePagination,
)

router = ChargeCodeAPIRouter()


@router.post('/list_tenant_charge_codes', response_model=ListTenantChargeCodesResponseDto)
async def list_tenant_charge_codes(request: Request, request_dto: ListTenantChargeCodesRequestDto):
    filters = request_dto.filters or AllowedFilterFields()

    typesense_search = True

    if request.state.platform_mode == PlatformModes.LOGISTICS.value:
        filters.tenant_entity_ids = [request.state.current_tenant_entity_id]
        request_dto.sort_by = 'created_at'
        request_dto.sort_order = 'desc'

    if request.state.platform_mode == PlatformModes.ADMIN_CENTER.value:
        request_dto.sort_by = 'created_at'
        request_dto.sort_order = 'desc'
        typesense_search = False


    request_dto.filters = AllowedFilterFields(**filters.to_dict())

    context_headers = get_context_headers()

    request_dto_rename = request_dto.model_copy(deep=True)

    request_dto_rename.filters.oh_tenant_id = context_headers.get('x-tenant-oh-id')

    request_filter_keys = list(
        request_dto_rename.filters.to_dict(exclude_unset=True).keys()) if request_dto_rename.filters else []
    typesense_filter_keys = list(SearchTypeSenseChargeCodesFilters.model_fields.keys())

    if (request_dto_rename.filters
            and all(key in typesense_filter_keys for key in request_filter_keys)) and typesense_search:
        try:
            payload = request_dto_rename.model_dump(
                exclude_none=True,
                exclude_unset=True
            )


            payload['page_limit'] = MaxPageLimit.MAX_TYPESENSE_LIMIT.value

            user_set_sort = ("sort_by" in payload) or ("sort_order" in payload)
            if "filters" in payload:
                payload["filters"] = {
                    k: v for k, v in payload["filters"].items()
                    if k in SearchTypeSenseChargeCodesFilters.model_fields
                }
            payload.pop("sort_by", None)
            payload.pop("sort_order", None)
            ts_req = SearchTypeSenseChargeCodesRequest.model_validate(payload)
            ts_resp = SearchTypesenseChargeCodes(ts_req).run()

            typesense_pagination = TypesensePagination(
                total_count=ts_resp.total_count,
                page=ts_resp.page,
                page_limit=ts_resp.page_limit,
                total_pages=ts_resp.total_pages,
            )

            request_dto_rename.typesense_pagination = typesense_pagination
            request_dto_rename.page = 1

            hits = ts_resp.data or []

            ids = [int(item["charge_code_id"]) for item in hits if
                   "charge_code_id" in item and item["charge_code_id"] is not None]

            if ids:
                request_dto_rename.filters = AllowedFilterFields(
                    id=list(set(ids)) if len(ids) > 1 else ids[0]
                )
                if user_set_sort:
                    request_dto_rename.sort_by = request_dto.sort_by
                    request_dto_rename.sort_order = request_dto.sort_order
                request_dto = request_dto_rename
            else:
                request_dto_rename.filters = AllowedFilterFields(id=None)
        except Exception as e:
            logger.error(f"Typesense search failed — falling back to DB-only list. Error: {e}")

    return await ListTenantChargeCodes(request_dto=request_dto, db_session=request.state.db_session).run()
