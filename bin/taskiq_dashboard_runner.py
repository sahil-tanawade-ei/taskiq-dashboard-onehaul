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
from app.tkq import brokers, broker  # Import all brokers and default broker


def run_dashboard() -> None:
    """Run the Taskiq Dashboard admin panel."""
    if not settings.taskiq_dashboard.ENABLED:
        logger.info("Taskiq Dashboard is disabled. Set TASKIQ_DASHBOARD_ENABLED=true to enable.")
        return

    logger.info("Starting Taskiq Dashboard...")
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
    # The broker parameter here is optional and used for additional features.
    # We pass the default broker, but all brokers are monitored via middleware.
    app = TaskiqDashboard(
        api_token=settings.taskiq_dashboard.API_TOKEN,
        storage_type=settings.taskiq_dashboard.STORAGE_TYPE,
        database_dsn=database_dsn,
        # broker=broker,  # Pass default broker for additional features (optional)
        # All brokers (default, critical, high, low) are already sending metrics
        # via TaskiqAdminMiddleware with unique broker names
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
