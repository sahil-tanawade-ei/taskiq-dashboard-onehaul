import subprocess


def start_celery_worker() -> subprocess.Popen:
    print("📦 Starting Celery worker...")
    return subprocess.Popen([
        "celery",
        "-A", "celery_worker",
        "worker",
        "--loglevel=info"
    ])


def start_celery_flower() -> subprocess.Popen:
    print("🌸 Starting Celery Flower (no authentication)...")
    return subprocess.Popen([
        "celery",
        "-A", "celery_worker",
        "flower",
        "--port=5555"
    ])


def main():
    worker_proc = start_celery_worker()
    flower_proc = start_celery_flower()

    worker_proc.wait()
    flower_proc.wait()


if __name__ == "__main__":
    main()
