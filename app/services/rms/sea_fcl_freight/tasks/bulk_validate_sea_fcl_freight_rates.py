import asyncio

from app.db.primary_db.engine import get_primary_db_session
from app.services.rms.sea_fcl_freight.commands.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRates,
)
from app.services.rms.sea_fcl_freight.schemas.bulk_validate_sea_fcl_freight_rates import (
    BulkValidateSeaFclFreightRatesRequest,
)
from celery_worker import celery_app


@celery_app.task(queue="default")
def bulk_validate_sea_fcl_freight_rates_task(request_data: dict):
    async def run():
        async with get_primary_db_session() as session:
            request_dto = BulkValidateSeaFclFreightRatesRequest.model_validate(request_data)
            command = BulkValidateSeaFclFreightRates(request_dto=request_dto, db_session=session)
            result = await command.run()
            return result.to_dict()

    return asyncio.run(run())
