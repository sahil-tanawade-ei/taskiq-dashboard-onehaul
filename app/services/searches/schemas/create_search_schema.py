from app.services.searches.schemas import SearchRead, SearchCreate


class CreateSearchRequest(SearchCreate):
    pass


class CreateSearchResponse(SearchRead):
    pass