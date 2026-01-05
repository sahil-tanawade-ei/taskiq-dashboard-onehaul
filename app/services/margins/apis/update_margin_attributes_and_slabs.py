from starlette.requests import Request

from app.db.transaction import transaction
from app.services.margins.commands.update_margin_attributes_and_slabs import (
    UpdateMarginAttributesAndSlabs,
)
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.update_margin_attributes_and_slabs import (
    UpdateMarginAttributesAndSlabsRequest,
    UpdateMarginAttributesAndSlabsResponse,
)

router = MarginAPIRouter()

@router.put("/update_margin_attributes_and_slabs", response_model=UpdateMarginAttributesAndSlabsResponse)
async def update_margin_attributes_and_slabs(request: Request, request_dto: UpdateMarginAttributesAndSlabsRequest):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = UpdateMarginAttributesAndSlabs(request_dto=request_dto, db_session=db_session)
        margin_attribute_with_details = await command.execute()
        return UpdateMarginAttributesAndSlabsResponse(margin_attribute=margin_attribute_with_details)

