import os
import sys
from pathlib import Path

# Ensure the root directory is in PYTHONPATH so app imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from loguru import logger
from taskiq_dashboard import TaskiqDashboard

from app.core.config import settings
from app.tkq import brokers, broker, combined_broker, combined_scheduler  # Import all brokers, combined broker, and combined scheduler
# Import taskiq module to ensure tasks are registered before dashboard initializes
from app.core import taskiq  # noqa: F401


def discover_and_import_task_modules():
    """Discover and import all task modules so tasks are registered with brokers before scheduler reads schedules."""
    import importlib
    root_dir = Path(__file__).parent.parent
    
    # Always import core taskiq module
    try:
        importlib.import_module("app.core.taskiq")
        logger.debug("✅ Imported app.core.taskiq")
    except Exception as e:
        logger.warning(f"⚠️ Failed to import app.core.taskiq: {e}")
    
    # Search for any file inside a 'jobs' folder recursively
    # This finds app/services/rms/jobs/get_rate_detail_periodic.py, etc.
    for path in root_dir.glob("app/**/jobs/*.py"):
        if path.name == "__init__.py":
            continue
        
        # Convert path to module format: app.services.rms.jobs.get_rate_detail_periodic
        relative_path = path.relative_to(root_dir).with_suffix("")
        module_name = ".".join(relative_path.parts)
        
        try:
            importlib.import_module(module_name)
            logger.debug(f"✅ Imported task module: {module_name}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to import task module {module_name}: {e}")


def run_dashboard() -> None:
    """Run the Taskiq Dashboard admin panel."""
    if not settings.taskiq_dashboard.ENABLED:
        logger.info("Taskiq Dashboard is disabled. Set TASKIQ_DASHBOARD_ENABLED=true to enable.")
        return

    logger.info("Starting Taskiq Dashboard...")
    
    # Discover and import all task modules so tasks are registered with brokers
    # This ensures scheduled tasks are visible in the dashboard
    logger.info("Discovering and importing task modules...")
    discover_and_import_task_modules()

    # Log which brokers will be monitored
    broker_names = list(brokers.keys())
    logger.info(f"Monitoring {len(broker_names)} broker(s): {', '.join(broker_names)}")

    # Always use SQLite for dashboard storage
    storage_type = "sqlite"
    database_dsn = "sqlite+aiosqlite:///taskiq_dashboard.db"
    logger.info(f"Storage Type: {storage_type} (always SQLite)")
    logger.info(f"Database: {database_dsn}")

    app = TaskiqDashboard(
        api_token=settings.taskiq_dashboard.API_TOKEN,
        storage_type=storage_type,  # Always SQLite
        database_dsn=database_dsn,  # Always SQLite database
        broker=combined_broker,  # Combined broker wrapping all brokers
        scheduler=combined_scheduler,  # Combined scheduler with all schedule sources
        username=settings.taskiq_dashboard.USERNAME,  # Basic Auth username from config
        password=settings.taskiq_dashboard.PASSWORD,  # Basic Auth password from config
        host=settings.taskiq_dashboard.HOST,
        port=settings.taskiq_dashboard.PORT,
    )

    logger.info("✅ Taskiq Dashboard is running!")
    logger.info(f"🌐 Access the dashboard at: {settings.taskiq_dashboard.URL}")
    logger.info("Press Ctrl+C to stop.\n")

    try:
        app.run()
    except KeyboardInterrupt:
        logger.info("\n🛑 Received stop signal. Shutting down dashboard...")
    except Exception as e:
        logger.error(f"❌ Error running dashboard: {e}")
        raise


if __name__ == "__main__":
    run_dashboard()
