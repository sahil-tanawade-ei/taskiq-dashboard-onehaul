from fastapi import  Depends
from starlette.requests import Request

from app.services.charge_codes.charge_code_api_router import ChargeCodeAPIRouter
from app.services.charge_codes.commands.get_charge_code_labels import GetChargeCodeLabels
from app.services.charge_codes.schemas.get_charge_code_labels_schema import (
    GetChargeCodeConfigsRequest,
    GetChargeCodeConfigsResponse,
)

router = ChargeCodeAPIRouter()


@router.get("/get_charge_code_labels", response_model=GetChargeCodeConfigsResponse)
async def get_charge_code_labels(request: Request, request_dto: GetChargeCodeConfigsRequest = Depends()):
    db_session = request.state.db_session

    command = GetChargeCodeLabels(request_dto=request_dto, db_session=db_session)

    response = await command.run()

    return response
