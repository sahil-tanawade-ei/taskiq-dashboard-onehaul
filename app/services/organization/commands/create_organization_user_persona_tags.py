from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.organization_enums import OrganizationPersonaType
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_user_persona_tag_repository import (
    OrganizationUserPersonaTagRepository,
)
from app.services.organization.schemas.organization_user_persona_tag import OrganizationUserPersonaTagCreate
from app.services.organization.repositories.organization_persona_repository import OrganizationPersonaRepository


class CreateOrganizationUserPersonaTags(AsyncBaseCommand):
    def __init__(
        self,
        organization_persona_id: int,
        tags: list[str],
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session, with_transaction=True)
        self.organization_persona_id = organization_persona_id
        self.tags = tags or []
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.tag_repo = OrganizationUserPersonaTagRepository(db_session=db_session)

    async def execute(self) -> list[int]:
        organization_persona = await self.organization_persona_repo.get_organization_persona(self.organization_persona_id)
        persona_type = organization_persona.persona_type
        tenant_entity_id = organization_persona.tenant_entity_id
        created_tag_ids = []

        for tag in self.tags:
            if not tag or not tag.strip():
                continue

            try:
                create_dto = OrganizationUserPersonaTagCreate(
                    persona_type=persona_type,
                    tenant_entity_id=tenant_entity_id,
                    tag=tag.strip(),
                )

                created_tag = await self.tag_repo.create_organization_user_persona_tag(create_dto)
                created_tag_ids.append(created_tag.id)
            except Exception as e:
                raise AppValidationError(f"Error creating organization user persona tag: {e!s}") from e

        return created_tag_ids

