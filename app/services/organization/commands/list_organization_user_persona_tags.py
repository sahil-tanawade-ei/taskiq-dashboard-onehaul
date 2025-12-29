from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_user_persona_tag import OrganizationUserPersonaTag
from app.services.organization.repositories.organization_user_persona_tag_repository import (
    OrganizationUserPersonaTagRepository,
)
from app.services.organization.schemas.list_organization_user_persona_tags import (
    ListOrganizationUserPersonaTagsRequestDto,
    ListOrganizationUserPersonaTagsResponseDto,
)
from app.services.organization.schemas.organization_user_persona_tag import OrganizationUserPersonaTagReadSummary


class ListOrganizationUserPersonaTags(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationUserPersonaTagsRequestDto, tenant_entity_id: int, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.tag_repo = OrganizationUserPersonaTagRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
        self.db_session = db_session

    async def execute(self) -> ListOrganizationUserPersonaTagsResponseDto:
        stmt = (
            select(OrganizationUserPersonaTag)
            .where(OrganizationUserPersonaTag.tenant_entity_id == self.tenant_entity_id)
            .where(OrganizationUserPersonaTag.persona_type == self.request_dto.persona_type)
            .order_by(OrganizationUserPersonaTag.is_default.desc())
        )
        result = await self.db_session.execute(stmt)
        tags = list(result.scalars().all())


        tag_summaries = [
            OrganizationUserPersonaTagReadSummary.model_validate(tag) for tag in tags
        ]

        return ListOrganizationUserPersonaTagsResponseDto(
            data=tag_summaries,
            page=self.request_dto.page,
            page_limit=self.request_dto.page_limit,
            total_count=len(tag_summaries),
            total_pages=1,
        )
