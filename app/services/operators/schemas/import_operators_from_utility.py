from app.extensions.base_schema import BaseSchema


class ImportOperatorsFromUtilityRequest(BaseSchema):
    pass


class ImportOperatorsFromUtilityResponse(BaseSchema):
    success: bool
    message: str
    imported_operators_count: int
