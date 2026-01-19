import subprocess
import time
import os
import signal
import sys
from pathlib import Path

# Ensure the root directory is in PYTHONPATH so app imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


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
    # Use 'app.tkq:broker' as the target
    broker_path = "app.tkq:broker"
    scheduler_path = "app.tkq:scheduler"

    # Discovery pattern to avoid .venv crashes
    task_modules = discover_task_modules()
    print(f"🔍 Discovered {len(task_modules)} task modules: {task_modules}")

    commands = {
        "Worker": ["taskiq", "worker", broker_path, *task_modules],
        "Scheduler": ["taskiq", "scheduler", scheduler_path, *task_modules]
    }

    processes = {}

    try:
        for name, cmd in commands.items():
            print(f"🚀 Starting {name}...")
            processes[name] = subprocess.Popen(cmd)

        print("✅ Taskiq System is running. Press Ctrl+C to stop.")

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
            proc.wait()


if __name__ == "__main__":
    run_services()
