import time

from celery_worker import celery_app


@celery_app.task(queue="default")
def send_email(email: str):
    time.sleep(5)
    print(f"Sent email to {email}")
    return f"Email sent to {email}"
