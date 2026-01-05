from starlette.requests import Request

from app.services.margins.commands.list_margins import ListMargins
from app.services.margins.margin_api_router import MarginAPIRouter
from app.services.margins.schemas.list_margins import ListMarginsRequestDto, ListMarginsResponseDto

router = MarginAPIRouter()

@router.post("/list_margins", response_model=ListMarginsResponseDto)
async def list_margins(request: Request, request_dto: ListMarginsRequestDto):
    db_session = request.state.db_session
    response = await ListMargins(request_dto=request_dto, db_session=db_session).execute()
    return response
