from celery.schedules import crontab

from app.services.users.commands.cleanup_expired_sessions import CleanupExpiredSessions

CleanupExpiredSessions.as_task()

SCHEDULE_TASKS = [
    {
        "command": CleanupExpiredSessions,
        "schedule": crontab(hour=0, minute=0),
        "args": {},
    }
]
