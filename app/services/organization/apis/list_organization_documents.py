from fastapi import Query, Request

from app.services.organization.commands.list_organization_documents import ListOrganizationDocuments
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.list_organization_documents import (
    ListOrganizationDocumentsRequestDto,
    ListOrganizationDocumentsResponseDto,
)


router = OrganizationApiRouter()


@router.post("/list_organization_documents", response_model=ListOrganizationDocumentsResponseDto)
async def list_organization_documents(request: Request, request_dto: ListOrganizationDocumentsRequestDto = None):
    db_session = request.state.db_session
    if request_dto is None:
        request_dto = ListOrganizationDocumentsRequestDto()
    return await ListOrganizationDocuments(request_dto=request_dto, db_session=db_session).execute()

