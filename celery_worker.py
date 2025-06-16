import os
import importlib
from celery import Celery
from kombu import Queue
from app.core.config import settings

# Initialize Celery app
celery_app = Celery(
    "OneHaul",
    broker=settings.redis.url,
    backend=settings.redis.url,
)

# Celery Configuration
celery_app.conf.update(
    task_track_started=True,
    task_time_limit=30 * 60,
    task_default_queue="default",
    task_queues=(
        Queue("default"),
        Queue("emails"),
        Queue("reports"),
    )
)


def import_all_modules_from_package(package_path: str, base_package: str) -> None:
    # Dynamically imports all Python modules from the given package path.
    for filename in os.listdir(package_path):
        if filename.endswith(".py") and filename != "__init__.py":
            module_name = filename[:-3]
            full_import_path = f"{base_package}.{module_name}"
            importlib.import_module(full_import_path)


# Automatically import all task modules from app/tasks
task_path = os.path.join(os.path.dirname(__file__), "app", "tasks")
import_all_modules_from_package(task_path, "app.tasks")
