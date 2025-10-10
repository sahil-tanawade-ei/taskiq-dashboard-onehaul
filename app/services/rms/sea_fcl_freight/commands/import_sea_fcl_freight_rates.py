from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.constants.enums.rms_enums import SeaFclFreightRateState, RateDetailSessionState
from app.extensions.base_command import AsyncBaseCommand
from app.services.rms.commands.update_rate_detail_session import UpdateRateDetailSession
from app.services.rms.repositories.rate_detail_repository import RateDetailRepository
from app.services.rms.repositories.rate_detail_session_repository import RateDetailSessionRepository
from app.services.rms.schemas.update_rate_detail_session import UpdateRateDetailSessionRequest
from app.services.rms.sea_fcl_freight.models.sea_fcl_freight_rate import SeaFclFreightRate
from app.services.rms.sea_fcl_freight.repositories.sea_fcl_freight_rate_repository import SeaFclFreightRateRepository
from app.services.rms.sea_fcl_freight.schemas.import_sea_fcl_freight_rates_schema import \
    ImportSeaFclFreightRatesRequest, ImportSeaFclFreightRatesResponse
from utility_app.extensions.utils.read_file import ReadFile

from app.services.rms.sea_fcl_freight.schemas.sea_fcl_freight_rate import SeaFclFreightRateUpdate, \
    SeaFclFreightRateUpdateState
from app.utils.csv_manager import CSVManager


class ImportSeaFclFreightRates(AsyncBaseCommand):
    def __init__(self, request_dto: ImportSeaFclFreightRatesRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.rate_detail_session_repo = RateDetailSessionRepository(db_session=db_session)
        self.rate_repo = SeaFclFreightRateRepository(db_session=db_session)
        self.rate_detail_repo = RateDetailRepository(db_session=db_session)

    async def execute(self) -> ImportSeaFclFreightRatesResponse:
        rate_detail_id = int(self.request_dto.rate_detail_id)

        await self._import_rates(rate_detail_id=rate_detail_id)

        if self.request_dto.save_as_draft:
            await self.save_draft_rates(rate_detail_id=rate_detail_id)

        #rate_detail = await self.rate_detail_repo.find_by_id(rate_detail_id)

        #await self.rate_detail_repo.mark_as_active(rate_detail=rate_detail)

        if self.request_dto.rate_detail_session_id:
            await self._update_rate_detail_session(self.request_dto.rate_detail_session_id)

        await self.db_session.commit()

        return ImportSeaFclFreightRatesResponse()

    async def save_draft_rates(self, rate_detail_id: int):
        rate_detail_session = await self.rate_detail_session_repo.get_current_by_rate_detail_id(
            rate_detail_id=rate_detail_id)

        if rate_detail_session and rate_detail_session.content.data and rate_detail_session.content.data.get(
                'df_csv_url'):
            csv_url = rate_detail_session.content.data.get('df_csv_url')
            csv_data = ReadFile(file_path=csv_url).read_csv()

            filtered = csv_data[
                (csv_data['sea_fcl_freight_rate_id'].isnull() | (csv_data['sea_fcl_freight_rate_id'] == '')) & (
                        csv_data['is_valid'].astype(str).str.lower() == 'false')]
            filtered = filtered.reset_index(drop=True)

            csv_manager = CSVManager()

            df_csv_url = csv_manager.df_to_csv_url(
                filtered,
                filename="draft_sea_fcl_freight_rates.csv",
                tenant=getattr(self.request_dto, 'tenant', None)
            )

    async def _import_rates(self, rate_detail_id: int):
        query = (
            select(SeaFclFreightRate)
            .where(
                SeaFclFreightRate.rate_detail_id == rate_detail_id,
                SeaFclFreightRate.state.in_([
                    SeaFclFreightRateState.DRAFT.value,
                    SeaFclFreightRateState.REVIEWED.value
                ])
            )
        )

        rate = await self.db_session.execute(query)
        rates = rate.scalars().all()
        for rate in rates:
            dto = SeaFclFreightRateUpdateState(state=SeaFclFreightRateState.ACTIVE, id=rate.id)
            await self.rate_repo.update_sea_fcl_freight_rate_state(update_dto=dto)

    async def _update_rate_detail_session(self, rate_detail_session_id: int) -> None:
        update_dto = UpdateRateDetailSessionRequest.model_validate(
            {
                "id": rate_detail_session_id,
                "state": RateDetailSessionState.ACTIVE
            }
        )

        await UpdateRateDetailSession(db_session=self.db_session, request_dto=update_dto).run()
