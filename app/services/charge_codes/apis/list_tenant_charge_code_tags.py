from starlette.requests import Request

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.list_tenant_charge_code_tags import GetTenantChargeCodeTags
from app.services.charge_codes.schemas.list_tenant_charge_code_tags import (
    ListTenantChargeCodeTagsRequestDto,
    ListTenantChargeCodeTagsResponseDto,
)

router = ChargeCodeAPIRouter()


@router.post("/list_tenant_charge_code_tags", response_model=ListTenantChargeCodeTagsResponseDto)
async def get_tenant_charge_code_tags(
        request: Request,
        request_dto: ListTenantChargeCodeTagsRequestDto
):
    db_session = request.state.db_session
    response = await GetTenantChargeCodeTags(request_dto=request_dto, db_session=db_session).run()
    return response
