import asyncio
import importlib
import threading
import time
from pathlib import Path

from celery import Celery
from celery.signals import worker_process_init, worker_process_shutdown
from kombu import Queue

from app.core.config import settings
from app.core.redis_cache import redis_cache

# Initialize Celery app
celery_app = Celery("OneHaulBack-App")

celery_app.conf.update(
    broker_url=settings.redis.celery_broker_url,
    result_backend=settings.redis.celery_result_backend_url,
    # Explicitly disable SSL usage for broker/result backend when using plain redis:// URLs.
    # If you need TLS, set REDIS_URL to rediss:// and remove/adjust these options.
    broker_use_ssl=False,
    broker_transport_options={"ssl": False},
    result_backend_transport_options={"ssl": False},
    task_track_started=True,
    task_time_limit=30 * 60,
    task_default_queue="default",
    task_queues=(
        Queue("default"),
        Queue("emails"),
        Queue("reports"),
    ),
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
)

# Persistent event loop (one per worker process)
_loop = None
_loop_thread = None
_loop_lock = threading.Lock()


def start_loop():
    global _loop
    _loop = asyncio.new_event_loop()
    asyncio.set_event_loop(_loop)
    _loop.run_forever()


def run_async(coro):
    global _loop, _loop_thread
    with _loop_lock:
        if _loop is None:
            _loop_thread = threading.Thread(target=start_loop, daemon=True)
            _loop_thread.start()
            # Wait until loop is running
            while True:
                if _loop is not None and _loop.is_running():
                    break
                time.sleep(0.01)
    fut = asyncio.run_coroutine_threadsafe(coro, _loop)
    return fut.result()


def import_all_task_modules(base_dir: Path, base_package: str) -> None:
    for file in base_dir.rglob("tasks.py"):
        if file.name.startswith("_"):
            continue
        rel_path = file.with_suffix("").relative_to(base_dir).as_posix()
        module_name = f"{base_package}.{rel_path.replace('/', '.')}"
        try:
            importlib.import_module(module_name)
            print(f"✅ Imported task module: {module_name}")
        except Exception as e:
            print(f"❌ Failed to import task module {module_name}: {e}")


services_dir = Path(__file__).parent / "app" / "services"
import_all_task_modules(services_dir, "app.services")


def import_primary_db_models():
    from app.core.model_importer import import_all_models
    import_all_models()


def import_utility_db_models():
    from utility_app.core.model_importer import import_all_models
    import_all_models()


@worker_process_init.connect
def _on_worker_process_init(**kwargs):
    """Called in each worker process when it starts: ensure Redis is connected on the worker."""
    try:
        run_async(redis_cache.connect())
        print("✅ Redis connected in worker process")
    except Exception as e:
        print(f"❌ Failed to connect Redis in worker process: {e}")


@worker_process_shutdown.connect
def _on_worker_process_shutdown(**kwargs):
    """Disconnect Redis when the worker process is shutting down."""
    try:
        run_async(redis_cache.disconnect())
        print("✅ Redis disconnected in worker process")
    except Exception:
        pass


import_primary_db_models()
import_utility_db_models()
