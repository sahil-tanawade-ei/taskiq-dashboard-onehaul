import taskiq_fastapi
from taskiq import TaskiqScheduler
from taskiq.schedule_sources import LabelScheduleSource
from taskiq_redis import RedisAsyncResultBackend, RedisScheduleSource, RedisStreamBroker
from app.core.taskiq_dashboard_middleware import SafeTaskiqAdminMiddleware


from app.core.config import settings

# Queue configuration: (queue_name, redis_db_number)
QUEUES = [
    ("default", 1),
    ("critical", 2),
    ("high", 3),
    ("low", 4),
]

REDIS_URL = "redis://localhost:6379"

# 1. Result Backend
# This stores the return value of your tasks in Redis so your API can fetch them later.
result_backend = RedisAsyncResultBackend(
    redis_url=f"{REDIS_URL}/0",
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
        url=f"{REDIS_URL}/{db_number}",
        queue_name=queue_name,
    ).with_result_backend(result_backend)
    
    # Add DashboardMiddleware if dashboard is enabled
    if settings.taskiq_dashboard.ENABLED:
        broker_instance = broker_instance.with_middlewares(
            SafeTaskiqAdminMiddleware(
                url=settings.taskiq_dashboard.URL,
                api_token=settings.taskiq_dashboard.API_TOKEN,
                taskiq_broker_name=f"worker-{queue_name}",
                queue_name=queue_name,
            )
        )

    brokers[queue_name] = broker_instance

    # Create schedule source for this queue
    redis_sources[queue_name] = RedisScheduleSource(url=f"{REDIS_URL}/{db_number}")
    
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


# Combined broker for dashboard - wraps all brokers for consistent interface
class CombinedBroker:
    """A wrapper that combines multiple brokers for dashboard display.
    
    This allows the dashboard to work with all brokers (default, critical, high, low)
    by delegating startup/shutdown to all brokers. Note: All brokers are already
    monitored via middleware, so this is mainly for consistency and optional features.
    """
    
    def __init__(self, brokers_dict: dict, primary_broker):
        self.brokers = brokers_dict
        self.primary_broker = primary_broker  # Use primary broker for broker-specific operations
    
    async def startup(self):
        """Startup all brokers."""
        for broker in self.brokers.values():
            await broker.startup()
    
    async def shutdown(self):
        """Shutdown all brokers."""
        for broker in self.brokers.values():
            await broker.shutdown()
    
    # Delegate broker-specific operations to primary broker
    def __getattr__(self, name):
        """Delegate attribute access to primary broker for broker-specific operations."""
        return getattr(self.primary_broker, name)


# Combined scheduler for dashboard - aggregates all schedule sources from all schedulers
class CombinedScheduler:
    """A wrapper that combines multiple schedulers for dashboard display.
    
    This allows the dashboard to display schedules from all queues (default, critical, high, low)
    by aggregating all schedule sources into a single scheduler-like interface.
    """
    
    def __init__(self, schedulers_dict: dict):
        self.schedulers = schedulers_dict
        # Aggregate all sources from all schedulers
        self.sources = []
        for scheduler in schedulers_dict.values():
            self.sources.extend(scheduler.sources)
    
    async def startup(self):
        """Startup all schedulers."""
        for scheduler in self.schedulers.values():
            await scheduler.startup()
    
    async def shutdown(self):
        """Shutdown all schedulers."""
        for scheduler in self.schedulers.values():
            await scheduler.shutdown()


# Create combined broker for dashboard - wraps all brokers
combined_broker = CombinedBroker(brokers, broker)

# Create combined scheduler for dashboard - aggregates schedules from all queues
combined_scheduler = CombinedScheduler(schedulers)


# 3. FastAPI Initialization
# This line is CRITICAL. It tells Taskiq where your FastAPI app is located
# so that the 'TaskiqDepends' system works correctly for database sessions.
taskiq_fastapi.init(broker, "app.main:app")
taskiq_fastapi.init(critical_broker, "app.main:app")
taskiq_fastapi.init(high_broker, "app.main:app")
taskiq_fastapi.init(low_broker, "app.main:app")