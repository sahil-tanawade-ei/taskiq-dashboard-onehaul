from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.currencies.schemas.convert_tenant_currency import (
    ConvertTenantCurrencyRequest,
    ConvertTenantCurrencyResponse,
)


class ConvertTenantCurrency(AsyncBaseCommand):
    def __init__(self, request_dto: ConvertTenantCurrencyRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto

    def execute(self) -> ConvertTenantCurrencyResponse:
        converted_amount = self.request_dto.amount

        if self.request_dto.from_currency == self.request_dto.to_currency:
            converted_amount = self.request_dto.amount
        elif self.request_dto.from_currency == "INR" and self.request_dto.to_currency == "USD":
            converted_amount = self.request_dto.amount * 90

        return ConvertTenantCurrencyResponse.model_validate(
            {**self.request_dto.to_dict(), "converted_amount": converted_amount}
        )
