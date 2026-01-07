from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import Request

from app.constants.enums.organization_enums import OrganizationAction
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.commands.create_organization_stakeholder import (
    CreateOrganizationStakeholder,
)
from app.services.organization.commands.create_organization_user_persona_tags import (
    CreateOrganizationUserPersonaTags,
)
from app.services.organization.commands.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniqueness,
)
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.repositories.organization_user_repository import (
    OrganizationUserRepository,
)
from app.services.organization.schemas.create_organization_stakeholder import (
    CreateOrganizationStakeholderRequestDto,
)
from app.services.organization.schemas.create_organization_user import (
    CreateOrganizationUserRequest,
    CreateOrganizationUserResponse,
)
from app.services.organization.schemas.organization_user import OrganizationUserCreate
from app.services.organization.schemas.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniquenessRequestDto,
)
from app.services.tenant.commands.create_novu_subscriber import CreateNovuSubscriber
from app.services.tenant.schemas.create_novu_subscriber import CreateNovuSubscriberRequest
from app.services.users.commands.create_user import CreateUser
from app.services.users.schemas.create_user import CreateUserRequest
from app.services.users.schemas.user_schema import UserReadSummary
from app.utils.novu_helper import get_novu_subscriber_id


class CreateOrganizationUser(AsyncBaseCommand):
    def __init__(self, request: Request, request_dto: CreateOrganizationUserRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=True)
        self.request_dto = request_dto
        self.request = request
        self.tenant_entity_id = int(request.state.current_tenant_entity_id)
        self.organization_user_repo = OrganizationUserRepository(db_session=db_session)
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationUserResponse:
        # Validate organization user uniqueness
        organization_user_validation = await ValidateOrganizationUserUniqueness(
            request_dto=ValidateOrganizationUserUniquenessRequestDto(
                organization_persona_id=self.request_dto.organization_persona_id,
                email=self.request_dto.email,
            ),
            db_session=self.db_session,
        ).execute()

        if not organization_user_validation.is_valid:
            raise AppValidationError(organization_user_validation.message)

        if organization_user_validation.action == OrganizationAction.CREATE_USER.value:
            user = await self._create_user()
            user = UserReadSummary.model_validate(user)
        else:
            user = organization_user_validation.existing_user

        if organization_user_validation.action in (
                OrganizationAction.CREATE_USER.value,
                OrganizationAction.CREATE_ORGANIZATION_USER.value,
        ):
            organization_user_create_dto = OrganizationUserCreate(
                organization_id=self.request_dto.organization_id,
                organization_persona_id=self.request_dto.organization_persona_id,
                user_id=user.id,
                work_scope=self.request_dto.work_scope,
                tags=self.request_dto.tags,
            )
            organization_user = await self.organization_user_repo.create_organization_user(
                dto=organization_user_create_dto
            )

            await self._create_novu_subscriber(user_data={
                "reference_id": user.reference_id,
                "name": user.name,
                "email": user.email,
                "primary_mobile_country_code": user.primary_mobile_country_code,
                "primary_mobile_number": user.primary_mobile_number,
            })
        else:
            organization_user = organization_user_validation.existing_organization_user

        # Create organization contact tags if tags are provided
        if self.request_dto.tags:
            await self._create_organization_contact_tags()

        # Create organization stakeholder
        await self._create_organization_stakeholder(organization_user)

        response_data = {
            "id": organization_user.id,
            "organization_id": organization_user.organization_id,
            "organization_persona_id": organization_user.organization_persona_id,
            "user_id": organization_user.user_id,
            "state": organization_user.state,
            "work_scope": organization_user.work_scope,
            "tags": organization_user.tags,
            "user": user,
        }
        return CreateOrganizationUserResponse.model_validate(response_data)

    async def _create_organization_contact_tags(self):
        create_tags_command = CreateOrganizationUserPersonaTags(
            organization_persona_id=self.request_dto.organization_persona_id,
            tags=self.request_dto.tags,
            db_session=self.db_session,
        )

        created_tag_ids = await create_tags_command.execute()
        return created_tag_ids

    async def _create_user(self) -> UserReadSummary:
        create_user_dto = CreateUserRequest(
            email=self.request_dto.email,
            alternate_email=self.request_dto.alternate_email,
            name=self.request_dto.name,
            primary_mobile_number=self.request_dto.primary_mobile_number,
            primary_mobile_country_code=self.request_dto.primary_mobile_country_code,
            alternate_mobile_number=self.request_dto.alternate_mobile_number,
            alternate_mobile_country_code=self.request_dto.alternate_mobile_country_code,
            password="",
        )
        command = CreateUser(db_session=self.db_session, request=create_user_dto)
        user = await command.execute()
        return user

    async def _create_novu_subscriber(self, user_data: dict[str, Any]) -> Any:
        current_tenant = self.request.state.current_tenant

        subscriber_info = {
            "subscriber_id": get_novu_subscriber_id(current_tenant.oh_tenant_id, str(user_data['reference_id'])),
            "first_name": user_data["name"],
            "email": user_data["email"],
            "phone": f"{user_data['primary_mobile_country_code']}{user_data['primary_mobile_number']}"
        }

        create_novu_subscriber_dto = CreateNovuSubscriberRequest(**subscriber_info)

        response = await CreateNovuSubscriber(request_dto=create_novu_subscriber_dto).execute()

        return response.data

    async def _create_organization_stakeholder(self, organization_user: CreateOrganizationUserResponse):
        stakeholder_dto = self.request_dto.stakeholder

        create_stakeholder_dto = CreateOrganizationStakeholderRequestDto(
            organization_persona_id=self.request_dto.organization_persona_id,
            organization_user_id=organization_user.id,
            mapped_to=stakeholder_dto.mapped_to,
            stakeholder_id=stakeholder_dto.stakeholder_id,
            stakeholder_type=stakeholder_dto.stakeholder_type,
            functional_mapping_id=stakeholder_dto.functional_mapping_id,
            service_type=stakeholder_dto.service_type
        )

        command = CreateOrganizationStakeholder(request_dto=create_stakeholder_dto, db_session=self.db_session, tenant_entity_id=self.tenant_entity_id)
        organization_stakeholder = await command.execute()
        return organization_stakeholder
