from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.extensions.base_command import AsyncBaseCommand
from app.services.users.models.user import User
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniquenessRequestDto,
    ValidateOrganizationUserUniquenessResponseDto,
)
from app.services.users.schemas.user_schema import UserReadSummary
from app.constants.enums.organization_enums import OrganizationAction
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary


class ValidateOrganizationUserUniqueness(AsyncBaseCommand):
    """
    UI behavior (per screenshot):
    - If no user exists with same email -> allow creation (email unique)
    - If user exists and NOT linked to any organization -> allow linking to this org
    - If user exists and linked to any organization already -> block (duplicates not allowed)
    """

    def __init__(
        self,
        request_dto: ValidateOrganizationUserUniquenessRequestDto,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)

    async def execute(self) -> ValidateOrganizationUserUniquenessResponseDto:
        user = await self.db_session.execute(select(User).where(User.email == self.request_dto.email))
        user = user.scalar_one_or_none()
        if user is None:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=True,
                message="Email ID is unique",
                description="",
                existing_user=None,
                action=OrganizationAction.CREATE_USER.value,
                # existing_organization_user=None,
            )

        organization_user = None
        # Any existing organization_user row means the contact is already linked somewhere.
        if self.request_dto.organization_id is not None and self.request_dto.organization_persona_id is not None:
            organization_user_query = select(OrganizationUser).where(
                OrganizationUser.user_id == user.id,
                OrganizationUser.organization_id == self.request_dto.organization_id,
                OrganizationUser.organization_persona_id == self.request_dto.organization_persona_id,
            )
            organization_user_result = await self.db_session.execute(organization_user_query)
            organization_user = organization_user_result.scalars().first()

        if organization_user is None:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=True,
                message="Contact exists and will be linked to customer org",
                description="A contact with the same Email ID already exists. It will be linked to customer organisation since duplicates are not allowed. Edit email to add different contact or continue to link existing contact to customer organisation",
                existing_user=UserReadSummary.model_validate(user),
                # existing_organization_user=None,
                action=OrganizationAction.CREATE_ORGANIZATION_USER.value,
            )
        if organization_user is not None:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=False,
                message="Contact exists: Already linked to customer org.",
                description="A contact with the same Email ID already exists. It is already linked to customer organisation. Edit email to add different contact or continue to link existing contact to customer organisation",
                existing_user=UserReadSummary.model_validate(user),
                # existing_organization_user=OrganizationUserReadSummary.model_validate(organization_user),
                action=None,
            )

        return ValidateOrganizationUserUniquenessResponseDto(
            is_valid=True,
            message="",
            description="",
            existing_user=None,
            # existing_organization_user=None,
            action=None,
        )
