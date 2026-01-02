from datetime import date, datetime

from jinja2.lexer import operator_re
from sqlalchemy.ext.asyncio import AsyncSession

from app.extensions.base_command import AsyncBaseCommand
from app.services.searches.helper.fetch_week_days import fetch_week_ranges
from app.services.searches.search_sea_fcl_freight.schemas.filters_config import FiltersConfigRequest, \
    FiltersConfigResponse, WeekRange


class FiltersConfigs(AsyncBaseCommand):
    def __init__(self, request_dto: FiltersConfigRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto

    async def execute(self) -> FiltersConfigResponse:
        applicable_data = self._fetch_applicable_data()
        movement_types = applicable_data.get('movement_types', [])

        week_ranges = self._fetch_week_ranges(applicable_data.get('max_validity_end_date'))

        return FiltersConfigResponse(week_ranges=week_ranges, movement_types=movement_types,
                                     operator_ids=applicable_data.get('operator_ids', []))

    def _fetch_applicable_data(self, ):
        max_validity_end_date = today = date.today()
        movement_types = set()

        operator_ids = set()
        for rate in self.request_dto.rate_cards:
            if rate.validity_end_date and rate.validity_end_date.date() > max_validity_end_date:
                max_validity_end_date = rate.validity_end_date.date()

            for service in rate.services_data:
                if service.movement_type:
                    movement_types.add(service.movement_type)

                if service.operator_id:
                    operator_ids.add(service.operator_id)

        return {
            "max_validity_end_date": max_validity_end_date,
            "movement_types": list(movement_types),
            "operator_ids": list(operator_ids),

        }

    def _fetch_week_ranges(self, max_validity_end_date: date):
        week_ranges = fetch_week_ranges(validity_end_date=max_validity_end_date)
        week_ranges = [WeekRange(**w) for w in week_ranges]

        return week_ranges
