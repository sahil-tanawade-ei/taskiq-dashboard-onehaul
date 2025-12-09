from sre_parse import State
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.margins.repositories.margin_repository import MarginRepository
from app.services.margins.schemas.margin import MarginCreate
from app.services.margins.schemas.create_margin_scope import CreateMarginScopeResponse
from app.services.tenant.repositories.tenant_entity_repository import TenantEntityRepository
from app.services.tenant.models.tenant_entity import TenantEntity
from starlette.requests import Request


class CreateMarginScope(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: MarginCreate, db_session: AsyncSession):
        super().__init__(db_session)
        self.request_dto = request_dto
        self.margin_repo = MarginRepository(db_session)
        self.tenant_entity_repo = TenantEntityRepository(db_session)
        self.current_user = request.state.current_user

    async def execute(self):
        if self.request_dto.all_entities_selected:
            tenant_entities = await self.tenant_entity_repo.find_all_entities()
            self.request_dto.rate_owning_tenant_entity_ids = [tenant_entity.id for tenant_entity in tenant_entities]

        margin_create_dto = MarginCreate.model_validate({
            **self.request_dto.to_dict(),
            "added_by_user_id": self.current_user['id']
        })

        existing_margin = await self.margin_repo.find_existing_margin_by_scope(
            margin_type=margin_create_dto.margin_type,
            service_type=margin_create_dto.service_type,
            margin_applicability=margin_create_dto.margin_applicability,
            rate_type=margin_create_dto.rate_type,
            rate_owning_tenant_entity_ids=margin_create_dto.rate_owning_tenant_entity_ids
        ).first()

        if existing_margin:
            raise AppValidationError(
                message="Margin already exists for this scope",
                details={
                    "margin_id": existing_margin.id,
                    "margin_type": existing_margin.margin_type,
                    "service_type": existing_margin.service_type,
                    "margin_applicability": existing_margin.margin_applicability,
                    "rate_type": existing_margin.rate_type,
                    "rate_owning_tenant_entity_ids": existing_margin.rate_owning_tenant_entity_ids,
                    "state": existing_margin.state,
                }
            )

        created_margin = await self.margin_repo.create_margin(margin_create_dto)

        return CreateMarginScopeResponse(id=created_margin.id, message="Margin scope created successfully")

