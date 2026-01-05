from starlette.requests import Request

from app.services.margins.commands.validate_slabs_data import ValidateSlabsData
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.validate_slabs_data import (
    ValidateSlabsDataRequest,
    ValidateSlabsDataResponse,
)

router = MarginAPIRouter()

@router.post("/validate_slabs_data", response_model=ValidateSlabsDataResponse)
async def validate_slabs_data(request: Request, request_dto: ValidateSlabsDataRequest):
    db_session = request.state.db_session
    command = ValidateSlabsData(request_dto=ValidateSlabsDataRequest.model_validate(request_dto), db_session=db_session)
    response = await command.execute()
    return response

