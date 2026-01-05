from fastapi import Request

from app.db.transaction import transaction
from app.services.organization.commands.create_organization_document import (
    CreateOrganizationDocument,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.create_organization_document import (
    CreateOrganizationDocumentRequestDto,
    CreateOrganizationDocumentResponseDto,
)

router = OrganizationApiRouter()


@router.post("/create_organization_document", response_model=CreateOrganizationDocumentResponseDto)
async def create_organization_document(request: Request, request_dto: CreateOrganizationDocumentRequestDto):
    db_session = request.state.db_session

    async with transaction(db_session):
        command = CreateOrganizationDocument(request_dto=request_dto, db_session=db_session)
        response = await command.execute()
        return response
