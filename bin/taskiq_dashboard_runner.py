"""
Taskiq Dashboard Runner

This script runs the Taskiq Dashboard admin panel for monitoring and managing Taskiq tasks.
The dashboard provides a web interface to view task execution, schedules, and worker status.

Usage:
    python bin/taskiq_dashboard_runner.py

Environment Variables:
    TASKIQ_DASHBOARD_ENABLED: Enable/disable dashboard (default: True)
    TASKIQ_DASHBOARD_API_TOKEN: Secret token for accessing dashboard API (default: supersecret)
    TASKIQ_DASHBOARD_URL: URL where dashboard is accessible (default: http://localhost:8001)
    TASKIQ_DASHBOARD_HOST: Host to bind dashboard to (default: 0.0.0.0)
    TASKIQ_DASHBOARD_PORT: Port to bind dashboard to (default: 8001)
    TASKIQ_DASHBOARD_STORAGE_TYPE: Storage type - 'postgresql' or 'sqlite' (default: postgresql)
    TASKIQ_DASHBOARD_DATABASE_DSN: Database connection string (optional, will use main DB if not set)
"""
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
    logger.info(f"Dashboard URL: {settings.taskiq_dashboard.URL}")
    logger.info(f"Dashboard Host: {settings.taskiq_dashboard.HOST}")
    logger.info(f"Dashboard Port: {settings.taskiq_dashboard.PORT}")
    logger.info(f"Storage Type: {settings.taskiq_dashboard.STORAGE_TYPE}")
    
    # Log which brokers will be monitored
    broker_names = list(brokers.keys())
    logger.info(f"Monitoring {len(broker_names)} broker(s): {', '.join(broker_names)}")

    # Determine database DSN
    # If not explicitly set, try to use the main database connection
    if settings.taskiq_dashboard.DATABASE_DSN:
        database_dsn = settings.taskiq_dashboard.DATABASE_DSN
    else:
        # Try to use main database for dashboard storage
        try:
            db_url = settings.database.url
            if db_url.startswith("postgresql+asyncpg://"):
                database_dsn = db_url.replace("postgresql+asyncpg://", "postgresql://")
            elif db_url.startswith("postgresql://"):
                database_dsn = db_url
            else:
                # Fallback to SQLite if database URL format is unexpected
                logger.warning("Unexpected database URL format, falling back to SQLite")
                database_dsn = "sqlite+aiosqlite:///taskiq_dashboard.db"
                settings.taskiq_dashboard.STORAGE_TYPE = "sqlite"
        except Exception as e:
            # Fallback to SQLite if database settings are not available
            logger.warning(f"Database settings not available ({e}), falling back to SQLite")
            database_dsn = "sqlite+aiosqlite:///taskiq_dashboard.db"
            settings.taskiq_dashboard.STORAGE_TYPE = "sqlite"

    # Create dashboard app
    # Note: Each broker already has TaskiqAdminMiddleware attached with unique names
    # (worker-default, worker-critical, worker-high, worker-low), so the dashboard
    # will receive metrics from all brokers automatically.
    # We pass the combined broker and combined scheduler which aggregate all queues
    # (default, critical, high, low) for consistent dashboard integration.
    app = TaskiqDashboard(
        api_token=settings.taskiq_dashboard.API_TOKEN,
        storage_type=settings.taskiq_dashboard.STORAGE_TYPE,
        database_dsn=database_dsn,
        broker=combined_broker,  # Combined broker wrapping all brokers
        scheduler=combined_scheduler,  # Combined scheduler with all schedule sources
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
