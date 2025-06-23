import importlib
from pathlib import Path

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


def import_all_modules_from_package(package_path: Path, base_package: str) -> None:
    for filepath in package_path.iterdir():
        filename = filepath.name
        if filename.endswith(".py") and filename != "__init__.py":
            module_name = filename[:-3]
            full_import_path = f"{base_package}.{module_name}"
            importlib.import_module(full_import_path)


# Automatically import all task modules from app/tasks
task_path = Path(__file__).parent / "app" / "tasks"
import_all_modules_from_package(task_path, "app.tasks")