from sqlalchemy.ext.asyncio import AsyncSession

from app.services.onefx.commands.get_tenant_onefx_exchange_rate import GetTenantOnefxExchangeRate
from app.services.onefx.schemas.get_tenant_onefx_exchange_rate import (
    GetTenantOnefxExchangeRateRequest,
)


async def get_converted_amount(
        db_session: AsyncSession,
        amount: float,
        from_currency: str,
        to_currency: str,
        source: str = "onefx"
) -> float:
    if not amount:
        return 0.0

    if from_currency == to_currency:
        return amount

    exchange_rate_dto = GetTenantOnefxExchangeRateRequest.model_validate(
        {
            "from_currency": from_currency,
            "to_currency": to_currency,
            "source": source
        }
    )

    exchange_rate = await GetTenantOnefxExchangeRate(
        db_session=db_session, request_dto=exchange_rate_dto
    ).run()

    conversion_rate = exchange_rate.rate if exchange_rate else 1.0

    return amount * conversion_rate
