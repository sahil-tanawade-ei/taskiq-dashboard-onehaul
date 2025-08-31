from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, with_loader_criteria

from app.constants.enums.rms_enums import RateDetailState
from app.core.error_handler import AppValidationError
from app.extensions.base_command import AsyncBaseCommand
from app.services.organization.models.organization_user import OrganizationUser
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.models.rate_document import RateDocument
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.schemas.get_rate_detail import GetRateDetailRequest, GetRateDetailResponse


class GetRateDetail(AsyncBaseCommand):
    def __init__(self, request_dto: GetRateDetailRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session, with_transaction=False)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> GetRateDetailResponse:
        query = (
            select(RateDetail)
            .options(
                selectinload(RateDetail.organization),
                selectinload(RateDetail.organization_user)
                .selectinload(OrganizationUser.user),
                selectinload(RateDetail.procuring_entity),
                selectinload(RateDetail.procured_by_user),
                selectinload(RateDetail.rate_documents),
                with_loader_criteria(
                    RateDocument,
                    RateDocument.state == RateDetailState.ACTIVE.value
                ),
                selectinload(RateDetail.added_by_user),
                selectinload(RateDetail.sea_fcl_freight_rates),
            )
            .where(RateDetail.id == self.request_dto.id)
        )

        result = await self.db_session.execute(query)
        rate_detail = result.scalars().first()

        if rate_detail is None:
            raise AppValidationError(f"Rate detail with id {self.request_dto.id} does not exist.")

        rate_detail.rate_proofs = rate_detail.rate_documents

        return GetRateDetailResponse.model_validate(rate_detail)
