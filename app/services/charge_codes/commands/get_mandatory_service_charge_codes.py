from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.repositories.tenant_charge_code_repository import TenantChargeCodeRepository


class GetMandatoryServiceChargeCodes(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session, False)
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self)-> dict[str, list[str]]:
        data = await self.charge_code_repo.fetch_mandatory_service_charge_codes()

        response = { }
        for charge_codes in data:
            service = charge_codes[0]
            code = charge_codes[1]
            id = charge_codes[2]
            key = f"{code}_{id}"
            if service not in response:
                response[service] = [key]
            else:
                response[service].append(key)

        return response
