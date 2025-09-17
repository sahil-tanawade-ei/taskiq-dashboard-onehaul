from fastapi import Depends
from starlette.requests import Request

from app.services.product_seat.product_seat_api_router import ProductSeatApiRouter
from app.services.product_seat.commands.list_tenant_product_seats import ListTenantProductSeats
from app.services.product_seat.schema.list_tenant_product_seats_schema import (
    ListTenantProductSeatsRequestDto,
    ListTenantProductSeatsResponseDto,
)

router = ProductSeatApiRouter()


@router.post("/list_tenant_product_seats", response_model=ListTenantProductSeatsResponseDto)
async def list_tenant_product_seats(
    request: Request,
    request_dto: ListTenantProductSeatsRequestDto,
):
    db_session = request.state.db_session
    return await ListTenantProductSeats(request, request_dto, db_session).execute()

