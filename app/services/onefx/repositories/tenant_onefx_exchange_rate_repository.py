from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_repository import BaseRepository
from app.services.onefx.models.tenant_onefx_exchange_rate import TenantOnefxExchangeRate
from app.services.onefx.schemas.tenant_onefx_exchange_rate import (
    TenantOnefxExchangeRateCreate,
    TenantOnefxExchangeRateRead,
)


class TenantOnefxExchangeRateRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=TenantOnefxExchangeRate)

    async def create(self, create_dto: TenantOnefxExchangeRateCreate) -> TenantOnefxExchangeRateRead:
        onefx_exchange_rate = await self.find_or_initialized_by(
            {
                "from_currency": create_dto.from_currency,
                "to_currency": create_dto.to_currency,
                "source": create_dto.source,
            }
        )

        update_fields = create_dto.to_dict(exclude_unset=True)

        for field, value in update_fields.items():
            setattr(onefx_exchange_rate, field, value)

        onefx_exchange_rate = await self.add_and_flush(onefx_exchange_rate)
        return TenantOnefxExchangeRateRead.model_validate(onefx_exchange_rate)
