from app.extensions.base_schema import BaseSchema


class ImportCommoditiesFromUtilityRequest(BaseSchema):
    pass


class ImportCommoditiesFromUtilityResponse(BaseSchema):
    success: bool
    message: str
    imported_commodities_count: int
