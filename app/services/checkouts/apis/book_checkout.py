from starlette.requests import Request

from app.db.transaction import transaction
from app.services.checkouts.checkout_api_router import CheckoutApiRouter
from app.services.checkouts.commands.book_checkout import BookCheckout
from app.services.checkouts.schemas.book_checkout import BookCheckoutResponse, BookCheckoutRequest

router = CheckoutApiRouter()


@router.post("/book_checkout", response_model=BookCheckoutResponse)
async def book_checkout(request: Request, request_dto: BookCheckoutRequest) -> BookCheckoutResponse:
    db_session = request.state.db_session

    async with transaction(db_session):
        return await BookCheckout(request=request, db_session=db_session, request_dto=request_dto).run()
