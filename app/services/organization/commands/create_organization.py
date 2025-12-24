from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.schemas.organzation_poc import OrganizationPocCreate
from app.services.organization.schemas.organization import OrganizationCreate
from app.services.organization.commands.create_organization_address import CreateOrganizationAddress
from app.services.organization.commands.create_organization_stakeholder import CreateOrganizationStakeholder
from app.services.organization.commands.create_organization_user import CreateOrganizationUser
from app.services.organization.commands.create_organization_document import CreateOrganizationDocument
from app.services.organization.commands.validate_organization_uniqueness import ValidateOrganizationUniqueness
from app.services.organization.commands.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniqueness,
)
from app.services.organization.commands.create_organization_persona import CreateOrganizationPersona
from app.constants.enums.organization_enums import OrganizationAction, OrganizationPersonaType
from app.services.organization.schemas.create_organization import (
    CreateOrganizationRequestDto,
    CreateOrganizationResponseDto,
)
from app.services.organization.schemas.create_organization_address import CreateOrganizationAddressRequestDto
from app.services.organization.schemas.create_organization_stakeholder import CreateOrganizationStakeholderRequestDto
from app.services.organization.schemas.create_organization_user import CreateOrganizationUserRequest, CreateOrganizationUserResponse
from app.services.organization.schemas.create_organization_document import CreateOrganizationDocumentRequestDto
from app.services.organization.schemas.organization import OrganizationReadSummary
from app.services.organization.schemas.create_organization_persona import CreateOrganizationPersonaRequestDto
from app.services.organization.schemas.organization_persona import OrganizationPersonaReadSummary
from app.services.organization.schemas.validate_organization_uniqueness import (
    ValidateOrganizationUniquenessRequestDto,
)
from app.services.organization.schemas.validate_organization_user_uniqueness import (
    ValidateOrganizationUserUniquenessRequestDto,
)
from app.services.users.schemas.user_schema import UserReadSummary
from app.services.organization.schemas.organization_user import OrganizationUserReadSummary
from app.services.organization.repositories.organization_repository import OrganizationRepository
from app.services.organization.repositories.organization_persona_repository import OrganizationPersonaRepository
from app.services.organization.schemas.organization import OrganizationCreate
from app.services.organization.schemas.create_organization_persona import OrganizationPersonaCreate
from app.services.users.commands.create_user import CreateUser
from app.services.users.schemas.create_user import CreateUserRequest
from app.constants.enums.organization_enums import OrganizationStakeholderMappedTo, OrganizationStakeholderType, OrganizationDocumentSourceType
from app.services.organization.schemas.create_organization import CreateOrganizationStakeholderDto


class CreateOrganization(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationRequestDto, db_session: AsyncSession, tenant_entity_id: int, current_user_id: int):
        super().__init__(db_session=db_session, with_transaction=True, request_dto=request_dto)
        self.request_dto = request_dto
        self.tenant_entity_id = tenant_entity_id
        self.current_user_id = current_user_id
        self.organization_repo = OrganizationRepository(db_session=db_session)
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationResponseDto:
        org_validation = await ValidateOrganizationUniqueness(
            request_dto=ValidateOrganizationUniquenessRequestDto(
                tax_number=self.request_dto.tax_number,
                country_id=self.request_dto.country_id,
                persona_type=self.request_dto.persona_type,
            ),
            current_user_id=self.current_user_id,
            tenant_entity_id=self.tenant_entity_id,
            db_session=self.db_session,
        ).execute()

        if org_validation.is_valid is False and org_validation.message:
            raise AppValidationError(org_validation.message)

        organization = None
        organization_persona = None

        if org_validation.action == OrganizationAction.CREATE_ORGANIZATION.value:
            organization = await self._create_organization()
        else:
            organization = org_validation.existing_organization

        if org_validation.action in (
            OrganizationAction.CREATE_ORGANIZATION.value,
            OrganizationAction.CREATE_ORGANIZATION_PERSONA.value,
        ):
            organization_persona = await self._create_organization_persona(organization)
        else:
            organization_persona = org_validation.existing_organization_persona

        legal_proof_document = await self._create_legal_proof_document(organization_persona)

        organization_user_validation = await ValidateOrganizationUserUniqueness(
            request_dto=ValidateOrganizationUserUniquenessRequestDto(
                organization_id=organization.id,
                organization_persona_id=organization_persona.id,
                email=self.request_dto.contact.email,
            ),
            db_session=self.db_session,
        ).execute()
        if organization_user_validation.is_valid is False:
            raise AppValidationError(organization_user_validation.message)

        if organization_user_validation.action == OrganizationAction.CREATE_USER.value:
            user = await self._create_user()
        else:
            user = organization_user_validation.existing_user

        if organization_user_validation.action in (OrganizationAction.CREATE_USER.value, OrganizationAction.CREATE_ORGANIZATION_USER.value):
            organization_user = await self._create_organization_user(organization, organization_persona, user)
        else:
            organization_user = organization_user_validation.existing_organization_user

        organization_address = await self._create_organization_address(organization_persona, user, organization_user)

        organization_stakeholder = await self._create_organization_stakeholder(organization_persona, organization_user)

        return CreateOrganizationResponseDto.model_validate({
            "organization_persona_id": organization_persona.id,
            "message": "Organization created successfully",
        })

    async def _create_organization(self):
        organization_create_dto = OrganizationCreate(
            legal_name=self.request_dto.legal_name,
            trade_name=self.request_dto.trade_name,
            country_id=self.request_dto.country_id,
            tax_number=self.request_dto.tax_number,
            owning_entity_id=self.tenant_entity_id,
            owner_id=self.current_user_id,
        )

        organization = await self.organization_repo.create_organization(dto=organization_create_dto)
        return organization

    async def _create_organization_persona(self, organization: OrganizationReadSummary):
        display_id = await self.organization_persona_repo.generate_display_id(self.request_dto.persona_type)

        organization_persona_create_dto = OrganizationPersonaCreate(
            organization_id=organization.id, 
            persona_type=self.request_dto.persona_type,
            tenant_entity_id=self.tenant_entity_id,
            business_name=self.request_dto.business_name,
            business_type=self.request_dto.business_type,
            display_id=display_id,
        )
        persona = await self.organization_persona_repo.create_organization_persona(dto=organization_persona_create_dto)
        return persona

    async def _create_user(self):
        create_user_dto = CreateUserRequest(
            email=self.request_dto.contact.email,
            name=self.request_dto.contact.name,
            primary_mobile_number=self.request_dto.contact.primary_mobile_number or "",
            primary_mobile_country_code=self.request_dto.contact.primary_mobile_country_code or "",
            alternate_mobile_number=self.request_dto.contact.alternate_mobile_number,
            alternate_mobile_country_code=self.request_dto.contact.alternate_mobile_country_code,
            password="",  # Password will be generated or set separately if needed
        )
        command = CreateUser(db_session=self.db_session, request=create_user_dto)
        user = await command.execute()
        return user

    async def _create_organization_user(self, organization: OrganizationReadSummary, organization_persona: OrganizationPersonaReadSummary, user: UserReadSummary):
        create_organization_user_dto = CreateOrganizationUserRequest(   
            organization_id=organization.id,
            organization_persona_id=organization_persona.id,
            user_id=user.id,
        )
        command = CreateOrganizationUser(request_dto=create_organization_user_dto, db_session=self.db_session)
        organization_user = await command.execute()
        return organization_user

    async def _create_organization_address(self, organization_persona: OrganizationPersonaReadSummary, user: UserReadSummary, organization_user: CreateOrganizationUserResponse):
        create_poc_dto = OrganizationPocCreate(
            organization_persona_id=organization_persona.id,
            organization_user_id=organization_user.id,
            name=user.name,
            primary_email=user.email,
            primary_mobile_number=user.primary_mobile_number,
            primary_mobile_country_code=user.primary_mobile_country_code,
            alternate_email=None, # TODO: Add alternate email in User first
            alternate_mobile_number=user.alternate_mobile_number,
            alternate_mobile_country_code=user.alternate_mobile_country_code,
            work_scope=user.work_scope,
        )

        create_address_dto = CreateOrganizationAddressRequestDto(
            organization_persona_id=organization_persona.id,
            name=self.request_dto.address.name,
            address_type=self.request_dto.address.address_type,
            is_sez=self.request_dto.address.is_sez,
            tax_number=self.request_dto.address.tax_number,
            address_line_1=self.request_dto.address.address_line_1,
            address_line_2=self.request_dto.address.address_line_2,
            city_id=self.request_dto.address.city_id,
            address_state_id=self.request_dto.address.address_state_id,
            country_id=self.request_dto.address.country_id,
            postal_code_id=self.request_dto.address.postal_code_id,
            tags=self.request_dto.address.tags,
            organization_poc=create_poc_dto,
            sez_proof=self.request_dto.address.sez_proof,
        )

        command = CreateOrganizationAddress(request_dto=create_address_dto, db_session=self.db_session)
        organization_address = await command.execute()
        return organization_address

    async def _create_organization_stakeholder(self, organization_persona: OrganizationPersonaReadSummary, organization_user: CreateOrganizationUserResponse):     
        stakeholder_dto = CreateOrganizationStakeholderDto(
            mapped_to=self.request_dto.stakeholder.mapped_to,
            stakeholder_id=self.request_dto.stakeholder.stakeholder_id,
            stakeholder_type=self.request_dto.stakeholder.stakeholder_type,
            stakeholder_rm_ids=self.request_dto.stakeholder.stakeholder_rm_ids,
            functional_mapping_id=self.request_dto.stakeholder.functional_mapping_id,
            service_type=self.request_dto.stakeholder.service_type
        )       

        create_stakeholder_dto = CreateOrganizationStakeholderRequestDto(
            organization_persona_id=organization_persona.id,
            organization_user_id=organization_user.id,
            mapped_to=stakeholder_dto.mapped_to,
            stakeholder_id=stakeholder_dto.stakeholder_id,
            stakeholder_type=stakeholder_dto.stakeholder_type,
            stakeholder_rm_ids=stakeholder_dto.stakeholder_rm_ids,
            functional_mapping_id=stakeholder_dto.functional_mapping_id,
            service_type=stakeholder_dto.service_type
        )

        command = CreateOrganizationStakeholder(request_dto=create_stakeholder_dto, db_session=self.db_session)
        organization_stakeholder = await command.execute()
        return organization_stakeholder

    async def _create_legal_proof_document(self, persona: OrganizationPersonaReadSummary):
        create_legal_proof_document_dto = CreateOrganizationDocumentRequestDto(
            organization_persona_id=persona.id,
            document_name=self.request_dto.legal_proof.document_name,
            document_type=self.request_dto.legal_proof.document_type,
            document_url=self.request_dto.legal_proof.document_url,   
            source_id=persona.id,
            source_type=OrganizationDocumentSourceType.ORGANIZATION_PERSONA.value,
        )
        await self._create_organization_document(create_legal_proof_document_dto)

    async def _create_organization_document(self, dto: CreateOrganizationDocumentRequestDto):
        command = CreateOrganizationDocument(request_dto=dto, db_session=self.db_session)
        organization_document = await command.execute()
        return organization_document
