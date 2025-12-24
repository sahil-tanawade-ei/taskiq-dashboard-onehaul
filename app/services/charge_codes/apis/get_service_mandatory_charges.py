from starlette.requests import Request

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.get_service_mandatory_charges import (
    GetServiceMandatoryCharges,
)
from app.services.charge_codes.schemas.get_service_mandatory_charges import (
    GetServiceMandatoryChargesRequest,
    GetServiceMandatoryChargesResponse,
)

router = ChargeCodeAPIRouter()


@router.post("/get_service_mandatory_charges", response_model=GetServiceMandatoryChargesResponse)
async def get_service_mandatory_charges(request: Request, request_dto: GetServiceMandatoryChargesRequest):
    db_session = request.state.db_session
    request_dto.tenant_entity_ids = [int(request.state.current_tenant_entity_id)]

    command = GetServiceMandatoryCharges(request_dto=request_dto, db_session=db_session)

    return await command.run()
