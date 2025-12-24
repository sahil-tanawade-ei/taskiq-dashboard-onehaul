from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_document_repository import (
    OrganizationDocumentRepository,
)
from app.services.organization.schemas.create_organization_document import (
    CreateOrganizationDocumentRequestDto,
    CreateOrganizationDocumentResponseDto,
    OrganizationDocumentCreate,
)


class CreateOrganizationDocument(AsyncBaseCommand):
    def __init__(self, request_dto: CreateOrganizationDocumentRequestDto, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.document_repo = OrganizationDocumentRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationDocumentResponseDto:
        document_create_dto = OrganizationDocumentCreate.model_validate(self.request_dto.to_dict())
        organization_document = await self.document_repo.create_organization_document(dto=document_create_dto)
        return CreateOrganizationDocumentResponseDto.model_validate(organization_document.to_dict())

