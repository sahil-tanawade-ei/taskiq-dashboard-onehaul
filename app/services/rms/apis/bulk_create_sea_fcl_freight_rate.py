from starlette.requests import Request

from app.services.rms.rms_api_router import RmsApiRouter
from app.services.rms.schemas.bulk_create_sea_fcl_freight_rate import BulkCreateSeaFclFreightRateResponse, \
    BulkCreateSeaFclFreightRateRequest

router = RmsApiRouter()


@router.post("/bulk_create_sea_fcl_freight_rate", response_model=BulkCreateSeaFclFreightRateResponse)
async def bulk_create_sea_fcl_freight_rate(request: Request, request_dto: BulkCreateSeaFclFreightRateRequest):
    return BulkCreateSeaFclFreightRateResponse.model_validate({
        "rate_detail_id": request_dto.rate_detail_id
    })
