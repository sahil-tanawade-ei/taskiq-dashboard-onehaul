from fastapi import Request

from app.services.organization.commands.discontinue_organization_persona import (
    DiscontinueOrganizationPersona,
)
from app.services.organization.organization_api_router import OrganizationApiRouter
from app.services.organization.schemas.discontinue_organization_persona import (
    DiscontinueOrganizationPersonaRequestDto,
    DiscontinueOrganizationPersonaResponseDto,
)

router = OrganizationApiRouter()


@router.post("/discontinue_organization_persona", response_model=DiscontinueOrganizationPersonaResponseDto)
async def discontinue_organization_persona(request: Request, request_dto: DiscontinueOrganizationPersonaRequestDto):
    db_session = request.state.db_session
    return await DiscontinueOrganizationPersona(request_dto=request_dto, db_session=db_session).execute()

