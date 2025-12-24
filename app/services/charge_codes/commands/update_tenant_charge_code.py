from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.services.charge_codes.helper.chargecodes_typesense_helper import (
    TypesenseChargeCodesHelper,
)

from app.constants.enums.charge_code_enums import TenantChargeCodeServiceState
from app.extensions.base_command import AsyncBaseCommand
from app.services.charge_codes.commands.index_typesense_charge_codes import (
    IndexTypeSenseChargeCodes,
)
from app.services.charge_codes.repositories.tenant_charge_code_repository import (
    TenantChargeCodeRepository,
)
from app.services.charge_codes.schemas.tenant_charge_code import TenantChargeCodeUpdate
from app.services.charge_codes.schemas.tenant_charge_code_service import (
    TenantChargeCodeServiceCreate,
    TenantChargeCodeServiceUpdate,
)
from app.services.charge_codes.schemas.update_tenant_charge_code_schema import (
    UpdateTenantChargeCodeRequest,
    UpdateTenantChargeCodeResponse,
)


class UpdateTenantChargeCode(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateTenantChargeCodeRequest, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.charge_code_repo = TenantChargeCodeRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantChargeCodeResponse:
        update_dto = TenantChargeCodeUpdate.model_validate(self.request_dto.to_dict())

        updated_charge_code = await self.charge_code_repo.update_tenant_charge_code(dto=update_dto)

        if self.request_dto.services:
            await self.update_tenant_charge_code_service()

        await IndexTypeSenseChargeCodes(db_session=self.db_session, charge_code_id=updated_charge_code.id).run()

        await self.db_session.commit()

        return UpdateTenantChargeCodeResponse(id=updated_charge_code.id)

    async def update_tenant_charge_code_service(self):
        from app.services.charge_codes.repositories.tenant_charge_code_service_repository import (
            TenantChargeCodeServiceRepository,
        )

        service_repo = TenantChargeCodeServiceRepository(db_session=self.db_session)

        existing_services = await service_repo.find_multiples({
            "tenant_charge_code_id": self.request_dto.id,
            "state": TenantChargeCodeServiceState.ACTIVE.value
        })

        existing_services_map = {service.id: service for service in existing_services}

        request_service_ids = set()

        for service_dto in self.request_dto.services:
            if hasattr(service_dto, 'id') and service_dto.id:
                request_service_ids.add(service_dto.id)
                update_dto = TenantChargeCodeServiceUpdate.model_validate(service_dto.to_dict())
                update_dto.state = TenantChargeCodeServiceState.ACTIVE
                await service_repo.update_tenant_charge_code_service(dto=update_dto)
            else:
                create_dto = TenantChargeCodeServiceCreate.model_validate(service_dto.to_dict())
                create_dto.tenant_charge_code_id = self.request_dto.id
                create_dto.state = TenantChargeCodeServiceState.ACTIVE
                await service_repo.create_charge_code_service(dto=create_dto)

        for existing_id, existing_service in existing_services_map.items():

            if existing_id not in request_service_ids:
                update_dto = TenantChargeCodeServiceUpdate(
                    id=existing_id,
                    state=TenantChargeCodeServiceState.INACTIVE
                )
                await service_repo.update_tenant_charge_code_service(dto=update_dto)
                self.delete_charge_code_document(existing_id)

    def delete_charge_code_document(self, document_id: int):
        ts_client = TypesenseChargeCodesHelper(oh_tenant_id=self.request_dto.oh_tenant_id)
        ts_client.delete_chargecodes_document(document_id)
