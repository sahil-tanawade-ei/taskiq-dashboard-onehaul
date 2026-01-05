from starlette.requests import Request

from app.db.transaction import transaction
from app.services.searches.commands.create_search import CreateSearch
from app.services.searches.commands.create_search_document import CreateSearchDocument
from app.services.searches.schemas.create_search_schema import (
    CreateSearchRequest,
    CreateSearchResponse,
)
from app.services.searches.search_api_router import SearchApiRouter

router = SearchApiRouter()


@router.post("/create_search", response_model=CreateSearchResponse)
async def create_search_sea_fcl_freight_requirement(request: Request,
                                                    request_dto: CreateSearchRequest):
    db_session = request.state.db_session

    async with transaction(db_session):
        search_dto = CreateSearchRequest.model_validate(request_dto)
        search_dto.created_by_user_id = request.state.user_id
        command = CreateSearch(request_dto=search_dto, db_session=db_session)

        result = await command.run()

        if request_dto.documents:
            await create_search_document(result.id, request_dto, db_session)

        return CreateSearchResponse.model_validate(
            result
        )


async def create_search_document(search_id: int, request_dto, db_session):
    for document in request_dto.documents:
        document.search_id = search_id
        command = CreateSearchDocument(request_dto=document, db_session=db_session)
        await command.run()
