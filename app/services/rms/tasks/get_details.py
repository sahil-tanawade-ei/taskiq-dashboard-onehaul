import asyncio

from app.db.primary_db.engine import get_primary_db_session
from app.services.rms.commands.get_rate_detail import GetRateDetail
from app.services.rms.schemas.get_rate_detail import GetRateDetailRequest
from celery_worker import celery_app


@celery_app.task(queue="default")
def get_celery_details(rate_detail_id: int):
    dto = GetRateDetailRequest.model_validate({'id': rate_detail_id})

    async def run():
        async with get_primary_db_session() as session:
            command = GetRateDetail(dto, db_session=session)
            result = await command.run()
            return result.to_dict()

    return asyncio.run(run())
