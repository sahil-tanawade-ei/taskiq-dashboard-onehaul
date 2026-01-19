import taskiq_fastapi
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_redis import ListQueueBroker, RedisAsyncResultBackend, RedisScheduleSource

from app.core.config import settings

# 1. Result Backend
# This stores the return value of your tasks in Redis so your API can fetch them later.
result_backend = RedisAsyncResultBackend(
    redis_url=str(settings.redis.REDIS_URL),
    result_ex_time=3600,  # Results will be deleted after 1 hour to save memory
)

# 2. The Broker
# The 'ListQueueBroker' is the most stable choice for Redis in production.
broker = ListQueueBroker(
    url=str(settings.redis.REDIS_URL),
).with_result_backend(result_backend)
redis_source = RedisScheduleSource(url=str(settings.redis.REDIS_URL))

# 3. The Scheduler (Optional)
# This allows you to run cron jobs or periodic tasks using the @broker.task(schedule=...) decorator.
scheduler = TaskiqScheduler(
    broker=broker,
    sources=[
        redis_source,
        LabelScheduleSource(broker)
    ]
)

# 4. FastAPI Initialization
# This line is CRITICAL. It tells Taskiq where your FastAPI app is located
# so that the 'TaskiqDepends' system works correctly for database sessions.
taskiq_fastapi.init(broker, "app.main:app")
