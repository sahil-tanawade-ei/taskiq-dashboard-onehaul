from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select


from app.constants.enums.organization_enums import (
    OrganizationDocumentCategory,
    OrganizationDocumentSourceType,
)
from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.commands.create_organization_document import (
    CreateOrganizationDocument,
)
from app.services.organization.repositories.organization_address_repository import (
    OrganizationAddressRepository,
)
from app.services.organization.repositories.organization_document_repository import (
    OrganizationDocumentRepository,
)
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.create_organization_document import (
    CreateOrganizationDocumentRequestDto,
)
from app.services.organization.schemas.update_organization_address import (
    UpdateOrganizationAddressRequestDto,
    UpdateOrganizationAddressResponseDto,
)
from app.services.organization.models.organization_address import OrganizationAddress
from app.constants.enums.organization_enums import OrganizationAddressState


class UpdateOrganizationAddress(AsyncBaseCommand):
    def __init__(self, request_dto: UpdateOrganizationAddressRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.tenant_entity_id = tenant_entity_id
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.address_repo = OrganizationAddressRepository(db_session=db_session)
        self.document_repo = OrganizationDocumentRepository(db_session=db_session)

    async def execute(self) -> UpdateOrganizationAddressResponseDto:
        organization_persona = await self.organization_persona_repo.find_persona_by_id_and_tenant(
            organization_persona_id=self.request_dto.organization_persona_id,
            tenant_entity_id=self.tenant_entity_id
        )
        if not organization_persona:
            raise AppNotFoundError(f"Organization persona with id {self.request_dto.organization_persona_id} not found")

        organization_address_query = select(OrganizationAddress).where(
            OrganizationAddress.id == self.request_dto.organization_address_id,
            OrganizationAddress.state == OrganizationAddressState.ACTIVE.value
        )
        result = await self.db_session.execute(organization_address_query)
        organization_address = result.scalar_one_or_none()
        if not organization_address:
            raise AppNotFoundError(f"Organization address with ID {self.request_dto.organization_address_id} not found")

        updated_address = await self._update_organization_address()

        if self.request_dto.is_sez == True and self.request_dto.sez_proof is not None:
            await self._mark_existing_sez_documents_inactive(updated_address.id)
            await self._create_sez_proof_document(updated_address.organization_persona_id, updated_address)

        if self.request_dto.is_sez == False and self.request_dto.sez_proof is None:
            await self._mark_existing_sez_documents_inactive(updated_address.id)

        response_data = {
            "id": updated_address.id,
            "state": updated_address.state,
        }
        return UpdateOrganizationAddressResponseDto.model_validate(response_data)

    async def _update_organization_address(self):
        address = await self.address_repo.find_by_id(self.request_dto.organization_address_id)
        if not address:
            raise AppNotFoundError(f"Organization address with ID {self.request_dto.organization_address_id} not found")

        address_data = self.request_dto.to_dict(mode="python")
        address_data.pop("organization_address_id", None)
        address_data.pop("sez_proof", None)

        updated_address = await self.address_repo.update_address(
            address=address,
            update_data=address_data
        )

        return updated_address

    async def _mark_existing_sez_documents_inactive(self, address_id: int):
        """Mark all existing SEZ documents for this address as inactive."""
        await self.document_repo.mark_sez_documents_as_inactive(
            source_id=address_id,
            source_type=OrganizationDocumentSourceType.ORGANIZATION_ADDRESS.value
        )

    async def _create_sez_proof_document(self, organization_persona_id: int, address):
        create_sez_proof_document_dto = CreateOrganizationDocumentRequestDto(
            organization_persona_id=organization_persona_id,
            source_id=address.id,
            source_type=OrganizationDocumentSourceType.ORGANIZATION_ADDRESS.value,
            document_name=self.request_dto.sez_proof.document_name,
            document_type=self.request_dto.sez_proof.document_type,
            document_category=OrganizationDocumentCategory.SEZ_PROOF.value,
            document_url=self.request_dto.sez_proof.document_url,
        )
        await self._create_organization_document(create_sez_proof_document_dto)

    async def _create_organization_document(self, dto: CreateOrganizationDocumentRequestDto):
        command = CreateOrganizationDocument(request_dto=dto, db_session=self.db_session)
        organization_document = await command.execute()
        return organization_document

