from app.extensions.base_command import AsyncBaseCommand


class FiltersConfig(AsyncBaseCommand):
    def __init__(self, request_dto: , db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.routes_repo = SearchSeaFclFreightRouteRepository(db_session=db_session)

    async def execute(self) -> GetRateCardResponse: