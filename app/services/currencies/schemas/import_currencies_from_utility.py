from app.extensions.base_schema import BaseSchema


class ImportCurrenciesFromUtilityRequest(BaseSchema):
    """
    Request schema for importing currencies from the utility service.
    This schema is used to validate the request data when importing currencies.
    """
    pass  # No specific fields are required for this request


class ImportCurrenciesFromUtilityResponse(BaseSchema):
    success: bool
    message: str
    imported_currencies_count: int
