from sqlalchemy import exists, and_
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.constants.enums.rms_enums import RateDetailSessionSessionType, RateAdditionMode, RateDetailState
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.models.rate_detail import RateDetail
from app.services.rms.models.rate_detail_session import RateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.sea_fcl_freight.schemas.list_sea_fcl_rate_details_schema import (
    ListSeaFclDraftRateDetailsResponse, DirectFilterFields, IndirectFilterFields,
    ListSeaFclDraftRateDetailsRequest, RateDetailWithSessions, RateDetailSessionRead)


class ListSeaFclFreightRateDetails(AsyncBaseCommand):
    def __init__(self, request_dto: ListSeaFclDraftRateDetailsRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> ListSeaFclDraftRateDetailsResponse:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        query = (
            select(RateDetail)
            .options(
                selectinload(RateDetail.rate_detail_sessions),
                selectinload(RateDetail.added_by_user),
                selectinload(RateDetail.organization),
            )
            .where(
                and_(
                    RateDetail.rate_addition_mode == RateAdditionMode.BULK_ADD.value,
                    RateDetail.state == RateDetailState.DRAFT.value,
                )
            )
        )

        if self.request_dto.draft_rates:
            completed_exists = exists().where(
                and_(
                    RateDetailSession.rate_detail_id == RateDetail.id,
                    RateDetailSession.session_type == RateDetailSessionSessionType.COMPLETED.value,
                )
            )
            query = select(RateDetail).where(~completed_exists).options(selectinload(RateDetail.rate_detail_sessions),
                                                                        selectinload(RateDetail.added_by_user),
                                                                        selectinload(RateDetail.organization))

        query = self.rate_detail_repo.apply_direct_filter(query, filters, DirectFilterFields.model_fields.keys())
        query = self.rate_detail_repo.apply_indirect_filter(query, filters, IndirectFilterFields.model_fields.keys())

        total_count = await self.rate_detail_repo.find_total_count_by_query(query)

        query = self.rate_detail_repo.apply_sorting(query, sort_by, sort_order)
        query = query.offset((page - 1) * page_limit).limit(page_limit)

        rate_details = await self.rate_detail_repo.execute_query(query)

        data = self.arrange_rate_details_with_sessions(rate_details)

        return ListSeaFclDraftRateDetailsResponse(
            data=data,
            total_count=total_count,
            page=page,
            page_limit=page_limit,
            total_pages=(total_count + page_limit - 1) // page_limit,
        )

    @staticmethod
    def arrange_rate_details_with_sessions(rate_details) -> list:
        results = []
        for rate_detail in rate_details:
            result = RateDetailWithSessions.model_validate(rate_detail)

            rate_detail_sessions = rate_detail.rate_detail_sessions
            if rate_detail_sessions:
                latest_session = max(rate_detail.rate_detail_sessions, key=lambda s: s.created_at)
                result.session = RateDetailSessionRead.model_validate(latest_session)

            results.append(result)
        return results
