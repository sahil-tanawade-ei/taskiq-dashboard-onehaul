import taskiq_fastapi
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_redis import RedisAsyncResultBackend, RedisScheduleSource, RedisStreamBroker

from app.core.config import settings

# Queue configuration: (queue_name, redis_db_number)
QUEUES = [
    ("default", 1),
    ("critical", 2),
    ("high", 3),
    ("low", 4),
]

# 1. Result Backend
# This stores the return value of your tasks in Redis so your API can fetch them later.
result_backend = RedisAsyncResultBackend(
    redis_url=f"{settings.redis.REDIS_URL}/0",
    result_ex_time=3600,  # Results will be deleted after 1 hour to save memory
)

# 2. Create Brokers for each queue
# Each broker instance is locked to a specific queue_name, ensuring workers
# only process tasks from their designated queue
brokers = {}
redis_sources = {}
schedulers = {}

for queue_name, db_number in QUEUES:
    # Create broker for this queue
    broker_instance = RedisStreamBroker(
        url=f"{settings.redis.REDIS_URL}/{db_number}",
        queue_name=queue_name,
    ).with_result_backend(result_backend)
    
    brokers[queue_name] = broker_instance
    
    # Create schedule source for this queue
    redis_sources[queue_name] = RedisScheduleSource(url=f"{settings.redis.REDIS_URL}/{db_number}")
    
    # Create scheduler for this queue
    schedulers[queue_name] = TaskiqScheduler(
        broker=broker_instance,
        sources=[
            redis_sources[queue_name],
            LabelScheduleSource(broker_instance)
        ]
    )

# Expose brokers as module-level variables for easy import
broker = brokers["default"]
critical_broker = brokers["critical"]
high_broker = brokers["high"]
low_broker = brokers["low"]

# Expose schedulers as module-level variables for easy import
scheduler = schedulers["default"]
critical_scheduler = schedulers["critical"]
high_scheduler = schedulers["high"]
low_scheduler = schedulers["low"]

# 3. FastAPI Initialization
# This line is CRITICAL. It tells Taskiq where your FastAPI app is located
# so that the 'TaskiqDepends' system works correctly for database sessions.
taskiq_fastapi.init(broker, "app.main:app")
