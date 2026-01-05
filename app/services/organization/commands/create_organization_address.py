from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.organization_enums import OrganizationDocumentSourceType
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.commands.create_organization_address_poc import (
    CreateOrganizationAddressPoc,
)
from app.services.organization.commands.create_organization_document import (
    CreateOrganizationDocument,
)
from app.services.organization.commands.create_organization_poc import CreateOrganizationPoc
from app.services.organization.repositories.organization_address_repository import (
    OrganizationAddressRepository,
)
from app.services.organization.schemas.create_organization_address import (
    CreateOrganizationAddressRequestDto,
    CreateOrganizationAddressResponseDto,
    OrganizationAddressCreate,
)
from app.services.organization.schemas.create_organization_address_poc import (
    OrganizationAddressPocCreateRequestDto,
)
from app.services.organization.schemas.create_organization_document import (
    CreateOrganizationDocumentRequestDto,
)
from app.services.organization.schemas.create_organization_poc import (
    CreateOrganizationPocRequestDto,
)
from app.services.organization.schemas.organization_address import OrganizationAddressRead


class CreateOrganizationAddress(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationAddressRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.address_repo = OrganizationAddressRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationAddressResponseDto:
        create_organization_address = await self._create_organization_address()

        if self.request_dto.is_sez:
            await self._create_sez_proof_document(self.request_dto.organization_persona_id, create_organization_address)

        create_organization_poc = await self._create_organization_poc()

        create_address_poc = await self._create_organization_address_poc(create_organization_address, create_organization_poc)

        return CreateOrganizationAddressResponseDto.model_validate({
            "organization_address_id": create_organization_address.id,
            "organization_poc_id": create_organization_poc.id,
            "organization_address_poc_id": create_address_poc.id,
        })

    async def _create_organization_address(self):
        address = self.request_dto
        address_data = address.to_dict()
        address_data.pop("organization_poc")

        address_data = {
            "organization_persona_id": self.request_dto.organization_persona_id,
            **address_data,
        }

        create_organization_address_request_dto = OrganizationAddressCreate.model_validate(address_data)

        create_organization_address = await self.address_repo.create_address(dto=create_organization_address_request_dto)

        return create_organization_address

    async def _create_organization_poc(self):
        poc = self.request_dto.organization_poc
        poc_data = poc.to_dict()

        poc_data = {
            "organization_persona_id": self.request_dto.organization_persona_id,
            **poc_data,
        }

        create_organization_poc_request_dto = CreateOrganizationPocRequestDto.model_validate(poc_data)

        create_organization_poc = await CreateOrganizationPoc(request_dto=create_organization_poc_request_dto, db_session=self.db_session).execute()

        return create_organization_poc

    async def _create_organization_address_poc(self, create_organization_address, create_organization_poc):
        address_poc_data = {
            "organization_address_id": create_organization_address.id,
            "organization_poc_id": create_organization_poc.id,
        }

        address_poc_request_dto = OrganizationAddressPocCreateRequestDto.model_validate(address_poc_data)

        create_address_poc = await CreateOrganizationAddressPoc(
            request_dto=address_poc_request_dto, db_session=self.db_session
        ).execute()

        return create_address_poc

    async def _create_sez_proof_document(self, organization_persona_id: int, address: OrganizationAddressRead):
        create_sez_proof_document_dto = CreateOrganizationDocumentRequestDto(
            organization_persona_id=organization_persona_id,
            source_id=address.id,
            source_type=OrganizationDocumentSourceType.ORGANIZATION_ADDRESS.value,
            document_name=self.request_dto.sez_proof.document_name,
            document_type=self.request_dto.sez_proof.document_type,
            document_category=self.request_dto.sez_proof.document_category,
            document_url=self.request_dto.sez_proof.document_url,        
        )
        await self._create_organization_document(create_sez_proof_document_dto)

    async def _create_organization_document(self, dto: CreateOrganizationDocumentRequestDto):
        command = CreateOrganizationDocument(request_dto=dto, db_session=self.db_session)
        organization_document = await command.execute()
        return organization_document