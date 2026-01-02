from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.checkouts.schemas.update_checkout_margin import (
    UpdateCheckoutMarginRequest,
    UpdateCheckoutMarginResponse,
)


class UpdateCheckoutMargin(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: UpdateCheckoutMarginRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)

    async def execute(self) -> UpdateCheckoutMarginResponse:
        return UpdateCheckoutMarginResponse(reference_id=self.request_dto.reference_id)
