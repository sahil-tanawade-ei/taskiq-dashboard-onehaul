import subprocess
import os
import sys
from pathlib import Path

# Ensure project root is on sys.path so package imports like `from app...` work
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def load_env_file(env_file: str) -> dict:
    """Load simple KEY=VALUE pairs from an env file into a dict.

    This is a minimal loader (ignores comments and blank lines). It strips
    surrounding single/double quotes from values.
    """
    env_path = Path(env_file)
    if not env_path.exists():
        return {}

    env: dict = {}
    with env_path.open() as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            # remove surrounding quotes if present
            if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                val = val[1:-1]
            env[key] = val
    return env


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


def start_celery_beat() -> subprocess.Popen:
    print("⏰ Starting Celery Beat...")
    return subprocess.Popen([
        "celery",
        "-A", "celery_worker",
        "beat",
        "--loglevel=info"
    ])


def main():
    worker_proc = start_celery_worker()
    beat_proc = start_celery_beat()
    flower_proc = start_celery_flower()

    # Wait on all child processes. If any exits, exit the runner.
    procs = [worker_proc, beat_proc, flower_proc]
    try:
        for p in procs:
            p.wait()
    except KeyboardInterrupt:
        for p in procs:
            try:
                p.terminate()
            except Exception:
                pass


if __name__ == "__main__":
    main()
