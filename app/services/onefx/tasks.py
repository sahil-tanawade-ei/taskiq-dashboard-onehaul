from celery.schedules import crontab

from app.services.onefx.commands.update_onefx_exchange_rates import UpdateOnefxExchangeRates

UpdateOnefxExchangeRates.as_task()


SCHEDULE_TASKS = [
    {
        "command": UpdateOnefxExchangeRates,
        "schedule": crontab(hour=8, minute=10),
        "args": {},
    }
]