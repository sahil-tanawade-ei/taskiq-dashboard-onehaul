from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.tenant.repositories.tenant_user_functional_mapping_repository import (
    TenantUserFunctionalMappingRepository,
)
from app.services.tenant.repositories.tenant_user_repository import TenantUserRepository
from app.services.tenant.schemas.tenant_user_functional_mapping import (
    TenantUserFunctionalMappingUpdate,
)
from app.services.tenant.schemas.update_tenant_user_functional_mapping import (
    UpdateTenantUserFunctionalMappingRequest,
    UpdateTenantUserFunctionalMappingResponse,
)
from app.services.users.repositories.user_session_repository import UserSessionRepository


class UpdateTenantUserFunctionalMapping(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: UpdateTenantUserFunctionalMappingRequest,
                 db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.request = request
        self.tenant_entity_user_repo = TenantUserFunctionalMappingRepository(self.db_session)
        self.user_session_repo = UserSessionRepository(db_session=db_session)

    async def execute(self) -> UpdateTenantUserFunctionalMappingResponse:
        current_user_session = await self.user_session_repo.find_by_id(self.request.state.session_id)

        if not current_user_session:
            raise AppValidationError("Session not found or invalid.")

        update_dto = TenantUserFunctionalMappingUpdate.model_validate(self.request_dto)

        functional_mapping = await (
            self.tenant_entity_user_repo.
            update_tenant_user_functional_mapping(update_dto=update_dto)
        )

        await self.user_session_repo.invalidate_user_session_cache(current_user_session)

        return UpdateTenantUserFunctionalMappingResponse.model_validate(functional_mapping)
