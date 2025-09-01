import importlib
import ssl
from pathlib import Path

from celery import Celery
from kombu import Queue

from app.core.config import settings
from app.db.primary_db.engine import get_primary_db_session

# Initialize Celery app
celery_app = Celery("OneHaulBack-App")

celery_app.conf.update(
    broker_url=settings.redis.url,
    result_backend=settings.redis.url,
    broker_use_ssl={"ssl_cert_reqs": ssl.CERT_NONE},
    redis_backend_use_ssl={"ssl_cert_reqs": ssl.CERT_NONE},
    task_track_started=True,
    task_time_limit=30 * 60,
    task_default_queue="default",
    task_queues=(
        Queue("default"),
        Queue("emails"),
        Queue("reports"),
    )
)


async def get_session():
    async with get_primary_db_session() as session:
        return session


def import_all_task_modules(base_dir: Path, base_package: str) -> None:
    for filepath in base_dir.rglob("tasks/*.py"):
        if filepath.name == "__init__.py":
            continue
        rel_path = filepath.relative_to(base_dir.parent)
        module_name = ".".join(rel_path.with_suffix("").parts)

        full_import_path = f"{base_package}.{module_name}"
        importlib.import_module(full_import_path)


services_dir = Path(__file__).parent / "app" / "services"
import_all_task_modules(services_dir, "app")


def import_primary_db_models():
    from app.core.model_importer import import_all_models
    import_all_models()


def import_utility_db_models():
    from utility_app.core.model_importer import import_all_models
    import_all_models()


import_primary_db_models()
import_utility_db_models()
