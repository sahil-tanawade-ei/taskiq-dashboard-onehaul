from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.models.tenant_user_functional_mapping import TenantUserFunctionalMapping
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import \
    TenantUserFunctionalMappingRepository
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.check_tenant_user_functional_mapping import CheckTenantUserFunctionalMappingRequest, \
    CheckTenantUserFunctionalMappingResponse


class CheckTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, db_session: AsyncSession, request_dto: CheckTenantUserFunctionalMappingRequest):
        super().__init__(db_session=db_session, request_dto=request_dto)
        self.tenant_user_repo = TenantUserRepository(db_session=db_session)
        self.functional_mapping_repo = TenantUserFunctionalMappingRepository(db_session=db_session)

    async def execute(self) -> CheckTenantUserFunctionalMappingResponse:
        tenant_user = await self.tenant_user_repo.find_by_id(self.request_dto.tenant_user_id)

        if not tenant_user:
            raise AppValidationError(details={'tenant_user': "not found"})

        mapping_exists = await self.functional_mapping_repo.duplicate_mapping_exists(
            tenant_user_id=self.request_dto.tenant_user_id,
            tenant_product_unit_id=self.request_dto.tenant_product_unit_id,
            tenant_entity_id=self.request_dto.tenant_entity_id,
            tenant_entity_branch_id=self.request_dto.tenant_entity_branch_id,
        )

        return CheckTenantUserFunctionalMappingResponse(
            mapping_exist=mapping_exists
        )
