from app.extensions.base_schema import BaseSchema


class ImportCurrenciesFromUtilityRequest(BaseSchema):
    pass

class ImportChargeCodesFromUtilityResponse(BaseSchema):
    success: bool
    message: str
    imported_charge_codes_count: int
