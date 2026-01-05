from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.error_handler import AppNotFoundError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_document import OrganizationDocument
from app.services.organization.models.organization_persona import OrganizationPersona
from app.services.organization.repositories.organization_document_repository import (
    OrganizationDocumentRepository,
)
from app.services.organization.repositories.organization_persona_repository import (
    OrganizationPersonaRepository,
)
from app.services.organization.schemas.list_organization_documents import (
    DirectFilterFields,
    IndirectFilterFields,
    ListOrganizationDocumentsRequestDto,
    ListOrganizationDocumentsResponseDto,
    OrganizationDocumentReadSummary,
)


class ListOrganizationDocuments(AsyncBaseCommand):
    def __init__(self, request_dto: ListOrganizationDocumentsRequestDto, db_session: AsyncSession, tenant_entity_id: int):
        super().__init__(db_session, False)
        self.request_dto = request_dto
        self.organization_persona_repo = OrganizationPersonaRepository(db_session=db_session)
        self.organization_document_repo = OrganizationDocumentRepository(db_session=db_session)
        self.tenant_entity_id = tenant_entity_id
    async def execute(self) -> ListOrganizationDocumentsResponseDto:
        organization_persona_id = self.request_dto.organization_persona_id
    
        persona_query = select(OrganizationPersona).where(
            OrganizationPersona.id == organization_persona_id,
            OrganizationPersona.tenant_entity_id == self.tenant_entity_id
        )
        persona_result = await self.db_session.execute(persona_query)
        persona = persona_result.scalar_one_or_none()

        if not persona:
            raise AppNotFoundError(f"Organization persona with id {organization_persona_id} not found")

        query = select(OrganizationDocument).where(
            OrganizationDocument.organization_persona_id == organization_persona_id
        )

        query = self.organization_document_repo.apply_direct_filter(
            query, self.request_dto.filters, allowed_fields=DirectFilterFields.model_fields.keys()
        )

        query = self.organization_document_repo.apply_indirect_filter(
            query, self.request_dto.filters, allowed_fields=IndirectFilterFields.model_fields.keys()
        )

        total_count = await self.organization_document_repo.find_total_count_by_query(query)

        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        query = query.offset((page - 1) * page_limit).limit(page_limit)

        # Apply sorting
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order
        query = self.organization_document_repo.apply_sorting(query, sort_by, sort_order)

        result = await self.db_session.execute(query)
        documents = result.scalars().all()

        document_data = []
        for doc in documents:
            doc_dict = {
                "id": doc.id,
                "organization_persona_id": doc.organization_persona_id,
                "document_name": doc.document_name,
                "document_type": doc.document_type,
                "document_url": doc.document_url,
                "document_category": doc.document_category,
                "verification_state": doc.verification_state,
                "state": doc.state,
                "created_at": doc.created_at,
                "updated_at": doc.updated_at,
            }
            document_data.append(OrganizationDocumentReadSummary.model_validate(doc_dict))

        return ListOrganizationDocumentsResponseDto(
            data=document_data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

