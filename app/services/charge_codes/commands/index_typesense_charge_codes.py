from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from utility_app.services.charge_codes.helper.bulk_index_charge_code_helper import (
    bulk_index_charge_codes,
)

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.core.error_handler import AppValidationError
from app.core.request_context import get_context_headers
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.models.tenant_charge_code_service import TenantChargeCodeService
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)


class IndexTypeSenseChargeCodes(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, charge_code_id: int = None):
        super().__init__(db_session)
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)
        self.charge_code_id = charge_code_id

    async def execute(self) -> None:
        query = select(TenantChargeCodeService).options(
            selectinload(TenantChargeCodeService.tenant_charge_code)
        ).where(TenantChargeCodeService.state == TenantChargeCodeServiceState.ACTIVE.value)

        if self.charge_code_id:
            query = query.where(TenantChargeCodeService.tenant_charge_code_id == self.charge_code_id)

        charge_codes = await self.charge_code_repo.execute_query(query=query)

        charge_codes_data = [{"charge_code_service": d.to_dict(), "charge_code": d.tenant_charge_code.to_dict()} for d in
                             charge_codes]
        try:
            context_headers = get_context_headers()
            bulk_index_charge_codes(chargecodes_data =charge_codes_data, oh_tenant_id= context_headers.get('x-tenant-oh-id'))
        except Exception:
            raise AppValidationError("Failed to index charge codes to Typesense")
        return None
