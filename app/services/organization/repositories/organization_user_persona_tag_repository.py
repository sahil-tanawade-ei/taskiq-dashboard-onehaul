from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.organization_enums import OrganizationPersonaType
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_user_persona_tag import OrganizationUserPersonaTag
from app.services.organization.schemas.organization_user_persona_tag import (
    OrganizationUserPersonaTagCreate,
    OrganizationUserPersonaTagRead,
)


class OrganizationUserPersonaTagRepository(BaseRepository):
    def __init__(self, db_session: AsyncSession):
        super().__init__(db_session=db_session, model=OrganizationUserPersonaTag)
        self.db_session = db_session

    async def create_organization_user_persona_tag(
        self, create_dto: OrganizationUserPersonaTagCreate
    ) -> OrganizationUserPersonaTagRead:
        try:
            # Normalize tag for matching (strip and lowercase)
            normalized_tag = create_dto.tag.strip().lower()

            # Check if tag already exists
            # Handle enum conversion (Pydantic converts enums to values with use_enum_values=True)
            persona_type_value = create_dto.persona_type
            if isinstance(persona_type_value, str):
                persona_type_enum = OrganizationPersonaType(persona_type_value)
            else:
                persona_type_enum = persona_type_value
            
            existing_tag = await self.find_by_normalized_tag(
                persona_type=persona_type_enum,
                tenant_entity_id=create_dto.tenant_entity_id,
                normalized_tag=normalized_tag
            )

            if existing_tag:
                return OrganizationUserPersonaTagRead.model_validate(existing_tag)

            # Create new tag
            tag_data = create_dto.to_dict()
            tag_data["normalized_tag"] = normalized_tag
            organization_user_persona_tag = OrganizationUserPersonaTag(**tag_data)

            await self.add_and_flush(organization_user_persona_tag)
            return OrganizationUserPersonaTagRead.model_validate(organization_user_persona_tag)
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while creating organization user persona tag: {e!s}"
            ) from e
        except Exception as e:
            raise AppDatabaseError(
                f"Unexpected error during organization user persona tag creation: {e!s}"
            ) from e

    async def find_by_normalized_tag(
        self,
        persona_type: OrganizationPersonaType,
        tenant_entity_id: int,
        normalized_tag: str,
    ) -> OrganizationUserPersonaTag | None:
        try:
            # Convert enum to value for database comparison
            persona_type_value = persona_type.value if isinstance(persona_type, OrganizationPersonaType) else persona_type
            stmt = (
                select(OrganizationUserPersonaTag)
                .where(OrganizationUserPersonaTag.persona_type == persona_type_value)
                .where(OrganizationUserPersonaTag.tenant_entity_id == tenant_entity_id)
                .where(OrganizationUserPersonaTag.normalized_tag == normalized_tag)
            )
            result = await self.db_session.execute(stmt)
            return result.scalar_one_or_none()
        except SQLAlchemyError as e:
            raise AppDatabaseError(
                f"Database error occurred while finding organization user persona tag: {e!s}"
            ) from e


