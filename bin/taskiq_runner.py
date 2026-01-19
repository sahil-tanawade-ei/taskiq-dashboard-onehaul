import subprocess
import time
import os
import signal
import sys
from pathlib import Path

# Ensure the root directory is in PYTHONPATH so app imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Queue priorities (ordered from highest to lowest priority)
QUEUES = ["critical", "high", "low", "default"]


def discover_task_modules():
    """Finds all core taskiq files and any .py files inside 'jobs' folders."""
    root_dir = Path(__file__).parent.parent
    modules = ["app.core.taskiq"]  # Always include the universal runner

    # Search for any file inside a 'jobs' folder recursively
    # This finds app/jobs/task.py, app/services/rms/jobs/task.py, etc.
    for path in root_dir.glob("app/**/jobs/*.py"):
        if path.name == "__init__.py":
            continue

        # Convert path to module format: app.services.rms.jobs.sample_task
        relative_path = path.relative_to(root_dir).with_suffix("")
        module_name = ".".join(relative_path.parts)
        modules.append(module_name)

    return modules


def run_services():
    """
    Runs TaskIQ workers with priority queues (like Sidekiq).
    
    Each queue gets its own worker process pointing to a specific broker instance.
    Tasks are routed to queues using:
    - @broker.task(queue="critical") for critical tasks
    - @broker.task(queue="high") for high priority tasks  
    - @broker.task(queue="low") for low priority tasks
    - @broker.task() or @broker.task(queue="default") for default priority
    """
    scheduler_path = "app.tkq:scheduler"

    # Discovery pattern to avoid .venv crashes
    task_modules = discover_task_modules()
    print(f"🔍 Discovered {len(task_modules)} task modules: {task_modules}")

    # Map queue names to their specific broker instances
    broker_paths = {
        "critical": "app.tkq:critical_broker",
        "high": "app.tkq:high_broker",
        "low": "app.tkq:low_broker",
        "default": "app.tkq:broker",
    }
    
    # Map queue names to their specific scheduler instances
    scheduler_paths = {
        "critical": "app.tkq:critical_scheduler",
        "high": "app.tkq:high_scheduler",
        "low": "app.tkq:low_scheduler",
        "default": "app.tkq:scheduler",
    }

    processes = {}

    try:
        # Start workers for each queue priority
        # Each worker points to a broker instance locked to that specific queue
        for queue in QUEUES:
            worker_name = f"Worker-{queue}"
            broker_path = broker_paths[queue]
            
            cmd = [
                "taskiq",
                "worker",
                broker_path,
                *task_modules
            ]
            print(f"🚀 Starting {worker_name} (queue: {queue})...")
            processes[worker_name] = subprocess.Popen(cmd)

        # Start schedulers for each queue priority
        # Each scheduler handles scheduled tasks for its specific queue
        # Tasks decorated with @broker.task(queue="critical", schedule=...) will be
        # picked up by the critical_scheduler and enqueued to the critical_broker
        for queue in QUEUES:
            scheduler_name = f"Scheduler-{queue}"
            scheduler_path = scheduler_paths[queue]
            
            cmd = [
                "taskiq",
                "scheduler",
                scheduler_path,
                *task_modules
            ]
            print(f"🚀 Starting {scheduler_name} (queue: {queue})...")
            processes[scheduler_name] = subprocess.Popen(cmd)

        print("\n✅ Taskiq System is running with priority queues:")
        print("   📊 Queue priorities (highest to lowest):")
        for i, queue in enumerate(QUEUES, 1):
            print(f"      {i}. {queue.upper()}")
        print("\n   Press Ctrl+C to stop.\n")

        while True:
            for name, proc in processes.items():
                if proc.poll() is not None:
                    print(f"❌ {name} process died (PID: {proc.pid}). Shutting down all...")
                    return
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n🛑 Received stop signal...")
    finally:
        for name, proc in processes.items():
            print(f"🧹 Terminating {name}...")
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                print(f"⚠️  {name} didn't terminate gracefully, forcing kill...")
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    run_services()
