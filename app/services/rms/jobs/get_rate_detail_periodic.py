from app.db.primary_db.engine import get_primary_db_session
from app.services.rms.schemas.get_rate_detail import GetRateDetailRequest
from app.tkq import critical_broker
from loguru import logger
from datetime import datetime, timezone, timedelta
logger.info("✅ sample_task.py module loaded by Taskiq")


@critical_broker.task(task_name='get_rate_detail_periodic', schedule=[{"cron": "0 * * * *"}]) # every hour
async def get_rate_detail_periodic():
    dto = GetRateDetailRequest.model_validate({"id": 37})
    from app.services.rms.commands.get_rate_detail import GetRateDetail

    async with get_primary_db_session() as session:
        command = GetRateDetail(request_dto=dto, db_session=session)
        result = await command.run()
        return result.to_dict() if hasattr(result, "to_dict") else result
