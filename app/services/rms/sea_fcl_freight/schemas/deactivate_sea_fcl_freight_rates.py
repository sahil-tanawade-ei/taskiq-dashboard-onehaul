from app.extensions.base_schema import BaseSchema


class DeactivateSeaFclFreightRatesRequest(BaseSchema):
    sea_fcl_freight_rate_ids: list[int]


class DeactivateSeaFclFreightRatesResponse(BaseSchema):
    message: str = "Sea FCL Freight Rates deactivated successfully."
    sea_fcl_freight_rate_ids: list[int]
