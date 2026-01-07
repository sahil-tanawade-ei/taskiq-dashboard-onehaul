from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.constants.enums.organization_enums import OrganizationAction, OrganizationUserState
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_user import OrganizationUser
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary
from app.services.organization.schemas.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniquenessRequestDto,
    ValidateOrganizationUserUniquenessResponseDto,
)
from app.services.tenant.models.tenant_user import TenantUser
from app.services.users.models.user import User
from app.services.users.schemas.user_schema import UserReadSummary


class ValidateOrganizationUserUniqueness(AsyncBaseCommand):
    def __init__(
        self,
        request_dto: ValidateOrganizationUserUniquenessRequestDto,
        db_session: AsyncSession,
    ):
        super().__init__(db_session=db_session, with_transaction=False, request_dto=request_dto)

    async def execute(self) -> ValidateOrganizationUserUniquenessResponseDto:
        normalized_email = self.request_dto.email.lower().replace(" ", "")
        user = await self.db_session.execute(
            select(User).where(
                func.replace(func.lower(User.email), " ", "") == normalized_email
            )
        )
        user = user.scalar_one_or_none()
        if user is None:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=True,
                message="Email ID is unique",
                description="",
                existing_user=None,
                action=OrganizationAction.CREATE_USER.value
            )

        tenant_user_query = select(TenantUser).where(
            TenantUser.user_id == user.id
        )
        tenant_user_result = await self.db_session.execute(tenant_user_query)
        tenant_user = tenant_user_result.scalar_one_or_none()
        if tenant_user is not None:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=False,
                message="Tenant User cannot be added as a contact",
                description="A tenant user with the same Email ID already exists. It is already linked to a tenant user. Edit email to add different user to customer organisation.",
                existing_user=None,
                action=None,
            )

        organization_user = None
        organization_user_state = None
        if self.request_dto.organization_persona_id is not None:
            organization_user_query = select(OrganizationUser).where(
                OrganizationUser.user_id == user.id,
                OrganizationUser.organization_persona_id == self.request_dto.organization_persona_id,
            )
            organization_user_result = await self.db_session.execute(organization_user_query)
            organization_user = organization_user_result.scalars().first()

            if organization_user is not None:
                organization_user_state = organization_user.state

        if organization_user is None or organization_user_state == OrganizationUserState.INACTIVE.value:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=True,
                message="Contact exists and will be linked to customer org",
                description="A contact with the same Email ID already exists. It will be linked to customer organisation since duplicates are not allowed. Edit email to add different contact or continue to link existing contact to customer organisation",
                existing_user=UserReadSummary.model_validate(user),
                action=OrganizationAction.CREATE_ORGANIZATION_USER.value,
            )

        if organization_user is not None:
            return ValidateOrganizationUserUniquenessResponseDto(
                is_valid=False,
                message="Contact exists: Already linked to customer org.",
                description="A contact with the same Email ID already exists. It is already linked to customer organisation. Edit email to add different contact or continue to link existing contact to customer organisation",
                existing_user=UserReadSummary.model_validate(user),
                action=None,
            )

        return ValidateOrganizationUserUniquenessResponseDto(
            is_valid=True,
            message="",
            description="",
            existing_user=None,
            action=None,
        )
