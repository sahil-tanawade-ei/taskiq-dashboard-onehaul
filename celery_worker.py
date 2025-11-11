import asyncio
import importlib
import threading
import time
import os
from pathlib import Path
from typing import Optional, cast

from celery import Celery
from celery.signals import worker_process_init, worker_process_shutdown
from kombu import Queue

from app.core.config import settings
from app.core.redis_cache import redis_cache

# Initialize Celery app
celery_app = Celery("OneHaulBack-App")

# Prefer explicit CELERY env vars; fall back to settings.redis.REDIS_URL
broker_url = os.getenv("CELERY_BROKER_URL") or os.getenv("CELERY_BROKER") or settings.redis.REDIS_URL
result_backend = os.getenv("CELERY_RESULT_BACKEND_URL") or os.getenv(
    "CELERY_RESULT_BACKEND") or settings.redis.REDIS_URL

celery_app.conf.update(
    broker_url=broker_url,
    result_backend=result_backend,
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
_loop: Optional[asyncio.AbstractEventLoop] = None
_loop_thread: Optional[threading.Thread] = None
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
                # use getattr to avoid attribute access on None for static analyzers
                if _loop is not None and getattr(_loop, "is_running", lambda: False)():
                    break
                time.sleep(0.01)
    # at this point _loop should be initialized
    assert _loop is not None
    fut = asyncio.run_coroutine_threadsafe(coro, cast(asyncio.AbstractEventLoop, _loop))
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


def import_all_scheduler_modules(base_dir: Path, base_package: str):
    modules = []
    for file in base_dir.rglob("tasks.py"):
        if file.name.startswith("_"):
            continue

        rel = file.with_suffix("").relative_to(base_dir).as_posix()
        module_name = f"{base_package}.{rel.replace('/', '.')}"

        try:
            mod = importlib.import_module(module_name)
            modules.append(mod)
            print(f"✅ Imported scheduler module: {module_name}")
        except Exception as e:
            print(f"❌ Failed to import scheduler module {module_name}: {e}")

    return modules


def auto_configure_scheduler_tasks(celery_app):
    modules = import_all_scheduler_modules(
        base_dir=services_dir,
        base_package="app.services",
    )
    beat_schedule = {}

    for mod in modules:
        schedule_tasks = getattr(mod, "SCHEDULE_TASKS", None)
        if schedule_tasks and isinstance(schedule_tasks, list):
            for entry in schedule_tasks:

                command_cls = entry.get("command")
                schedule = entry.get("schedule")
                args = entry.get("args", {})

                if not command_cls:
                    continue
                try:
                    registered_task = None
                    try:
                        registered_task = command_cls.as_task()
                        print(f"ℹ️ Called {command_cls.__name__}.as_task() to register scheduled task")
                    except TypeError:
                        # as_task may accept parameters in some implementations; fall back
                        try:
                            command_cls.as_task()
                        except Exception:
                            pass
                except Exception as e:
                    print(f"❌ Error while registering scheduled task via {command_cls.__name__}.as_task(): {e}")

                # After attempting registration, determine task name
                try:
                    task_name = command_cls.get_task_name()
                except Exception as e:
                    print(f"❌ Failed to get task name for scheduled command {command_cls}: {e}")
                    continue

                if task_name not in celery_app.tasks:
                    print(
                        f"⚠️ Scheduled task '{task_name}' is not present in celery_app.tasks after registration attempt.")

                beat_schedule[task_name] = {
                    "task": task_name,
                    "schedule": schedule,
                    "args": [args],
                }
    if not hasattr(celery_app.conf, "beat_schedule") or celery_app.conf.beat_schedule is None:
        celery_app.conf.beat_schedule = {}

    celery_app.conf.beat_schedule.update(beat_schedule)


@worker_process_init.connect
def _on_worker_process_init(**kwargs):
    try:
        run_async(redis_cache.connect())
        print("✅ Redis connected in worker process")
    except Exception as e:
        print(f"❌ Failed to connect Redis in worker process: {e}")


@worker_process_shutdown.connect
def _on_worker_process_shutdown(**kwargs):
    try:
        run_async(redis_cache.disconnect())
        print("✅ Redis disconnected in worker process")
    except Exception:
        pass


auto_configure_scheduler_tasks(celery_app)

import_primary_db_models()
import_utility_db_models()
