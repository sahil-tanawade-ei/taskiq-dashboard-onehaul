from starlette.requests import Request

from app.db.transaction import transaction
from app.services.margins.commands.create_margin_attributes_and_slabs import CreateMarginAttributesAndSlabs
from app.services.margins.schemas.create_margin_attributes_and_slabs import CreateMarginAttributesAndSlabsRequest, CreateMarginAttributesAndSlabsResponse
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.margin_attribute import MarginAttributeRead

router = MarginAPIRouter()

@router.post("/create_margin_attributes_and_slabs", response_model=CreateMarginAttributesAndSlabsResponse)
async def create_margin_attributes_and_slabs(request: Request, request_dto: CreateMarginAttributesAndSlabsRequest):
    db_session = request.state.db_session
    async with transaction(db_session):
        command = CreateMarginAttributesAndSlabs(request_dto=request_dto, db_session=db_session)
        margin_attributes_read = await command.execute()
        return CreateMarginAttributesAndSlabsResponse(margin_attributes=margin_attributes_read)

