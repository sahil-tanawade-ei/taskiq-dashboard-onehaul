import pandas as pd
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from utility_app.extensions.utils.read_file import ReadFile

from app.constants.enums.rms_enums import SeaFclFreightRateState
from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.schemas.fetch_sea_fcl_sample_rates_schema import FetchSeaFclSampleRatesRequest, \
    FetchSeaFclSampleRatesResponse
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import SeaFclFreightRateRepository


class FetchSeaFclSampleRates(AsyncBaseCommand):
    def __init__(self, request_dto: FetchSeaFclSampleRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rates_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)

    async def execute(self) -> FetchSeaFclSampleRatesResponse:
        filters = self.request_dto.filters or {}
        page = max(self.request_dto.page, 1)
        page_limit = self.request_dto.page_limit
        sort_by = self.request_dto.sort_by
        sort_order = self.request_dto.sort_order

        rate_detail_id = filters.rate_detail_id

        if not rate_detail_id:
            raise AppDatabaseError(details={"error": "rate_detail_id is required"})

        rate_detail_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=rate_detail_id)


        if not rate_detail_session or not rate_detail_session.content.data or not rate_detail_session.content.data.get(
                'df_csv_url'):
            raise AppDatabaseError(details={"error": "No active rate detail session found"})
        csv_url = rate_detail_session.content.data.get('df_csv_url')

        csv_data = ReadFile(file_path=csv_url).read_csv()

        total_counts = await self.get_total_counts()

        sample_size = self.get_sample_size(total_counts)

        rate_ids = await self.fetch_random_sample_rates(sample_size)
        # Safely convert to numeric, coerce errors to NaN
        sea_fcl_ids = pd.to_numeric(csv_data['sea_fcl_freight_rate_id'], errors='coerce')
        # Only cast non-NaN values to int and filter using .loc for clarity and safety
        notna_mask = sea_fcl_ids.notna()
        isin_mask = sea_fcl_ids[notna_mask].astype(int).isin(rate_ids)
        filtered_df = csv_data.loc[notna_mask].loc[isin_mask]
        # Convert filtered_df to list of dicts for response
        data = filtered_df.to_dict(orient='records')
        x = FetchSeaFclSampleRatesResponse(data=data, total_count=total_counts, page=page, page_limit=page_limit,
                                           total_pages=1)

        return x

    async def get_total_counts(self):
        query = select(func.count()).select_from(SeaFclFreightRate)
        query = query.where(SeaFclFreightRate.rate_detail_id == self.request_dto.filters.rate_detail_id)
        result = await self.db_session.execute(query)
        return result.scalar() or 0

    async def fetch_random_sample_rates(self, sample_size: int):

        query = select(SeaFclFreightRate.id).where(
            SeaFclFreightRate.rate_detail_id == self.request_dto.filters.rate_detail_id,
            SeaFclFreightRate.state == SeaFclFreightRateState.DRAFT.value
        ).order_by(func.random()).limit(sample_size)

        result = await self.db_session.execute(query)

        rates = result.scalars().all()

        return rates

    @staticmethod
    def get_sample_size(total_counts: int) -> int:
        if total_counts <= 0:
            return 0
        if total_counts <= 5:
            sample_size = 5
        else:
            sample_size = int(total_counts * 0.1)
            if sample_size < 5:
                sample_size = 5
            if sample_size > 50:
                sample_size = 50
            if sample_size > total_counts:
                sample_size = total_counts
        return sample_size
