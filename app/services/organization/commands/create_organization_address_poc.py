from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.repositories.organization_address_poc_repository import (
    OrganizationAddressPocRepository,
)
from app.services.organization.schemas.create_organization_address_poc import (
    OrganizationAddressPocCreateRequestDto,
    CreateOrganizationAddressPocResponseDto,
    OrganizationAddressPocCreate,
)


class CreateOrganizationAddressPoc(AsyncBaseCommand):
    def __init__(
        self, request_dto: OrganizationAddressPocCreateRequestDto, db_session: AsyncSession
    ):
        super().__init__(db_session=db_session, with_transaction=True, request_dto=request_dto)
        self.request_dto = request_dto
        self.address_poc_repo = OrganizationAddressPocRepository(db_session=db_session)

    async def execute(self) -> CreateOrganizationAddressPocResponseDto:
        address_poc = await self.address_poc_repo.create_address_poc(dto=self.request_dto)

        return CreateOrganizationAddressPocResponseDto.model_validate(address_poc)
