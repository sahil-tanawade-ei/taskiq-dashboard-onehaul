import importlib
from pathlib import Path


def import_all_models():
    base_path = Path(__file__).resolve().parents[1]  # App/
    services_path = base_path / "services"

    for models_path in services_path.rglob("models"):
        if not models_path.is_dir():
            continue

        for file in models_path.glob("*.py"):
            if file.name.startswith("_"):
                continue

            module_path = file.with_suffix("").relative_to(base_path).as_posix()
            module_name = f"app.{module_path.replace('/', '.')}"
            try:
                importlib.import_module(module_name)
            except Exception as e:
                print(f"❌ Failed to import model {module_name}: {e}")
