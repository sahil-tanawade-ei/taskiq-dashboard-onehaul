from app.services.organization.models.organization_persona import OrganizationPersona
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.future import select
from sqlalchemy import Select, or_, and_, cast, Date
from typing import Any
from datetime import datetime

from app.constants.enums.organization_enums import OrganizationPersonaState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_repository import BaseRepository
from app.services.organization.models.organization_document import OrganizationDocument
from app.services.organization.schemas.create_organization_document import (
    OrganizationDocumentCreate,
    OrganizationDocumentRead,
)
from app.constants.enums.organization_enums import OrganizationDocumentCategory


class OrganizationDocumentRepository(BaseRepository):
    def __init__(self, db_session):
        super().__init__(db_session=db_session, model=OrganizationDocument)

    async def create_organization_document(self, dto: OrganizationDocumentCreate) -> OrganizationDocumentRead:
        try:
            organization_document = OrganizationDocument(**dto.to_dict())
            organization_document = await self.add_and_flush(organization_document)
            return OrganizationDocumentRead.model_validate(organization_document.to_dict())
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to create organization document", details={"error": str(e)})

    async def mark_sez_documents_as_inactive(self, source_id: int, source_type: str) -> None:
        """Mark all active SEZ documents for a given source as inactive."""
        try:
            query = select(OrganizationDocument).where(
                OrganizationDocument.source_id == source_id,
                OrganizationDocument.source_type == source_type,
                OrganizationDocument.document_category == OrganizationDocumentCategory.SEZ_PROOF.value,
                OrganizationDocument.state == OrganizationPersonaState.ACTIVE.value
            )
            result = await self.db_session.execute(query)
            documents = result.scalars().all()

            for document in documents:
                document.state = OrganizationPersonaState.INACTIVE.value
                await self.update_and_flush(document)
        except SQLAlchemyError as e:
            raise AppDatabaseError(message="Failed to mark SEZ documents as inactive", details={"error": str(e)})


    @staticmethod
    def apply_search_query_filter(query: Select, search_query: str) -> Select:
        if not search_query or not search_query.strip():
            return query

        search_term = f"%{search_query.strip()}%"
        query = query.where(
            or_(
                OrganizationDocument.document_name.ilike(search_term)
            )
        )
        return query

    @staticmethod
    def apply_added_by_user_id_filter(query: Select, added_by_user_id: int) -> Select:
        return query.join(OrganizationDocument.organization_persona).where(OrganizationPersona.added_by_user_id == added_by_user_id)

    @staticmethod
    def apply_addition_overlap_filter(query: Select, addition_overlap: Any) -> Select:
        if hasattr(addition_overlap, 'addition_start_date'):
            start_date = addition_overlap.addition_start_date
            end_date = addition_overlap.addition_end_date
        else:
            start_date = addition_overlap["addition_start_date"]
            end_date = addition_overlap["addition_end_date"]

        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)

        overlap_condition = and_(
            cast(OrganizationDocument.created_at, Date) <= end_date.date(),
            cast(OrganizationDocument.created_at, Date) >= start_date.date()
        )
        return query.where(overlap_condition)