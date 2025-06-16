from sqlalchemy.orm import declarative_base
import importlib
import pathlib

Base = declarative_base()


def import_all_models():
    """
    Dynamically import all model modules in services/*/models/
    so they are registered in Base.metadata for Alembic.
    """
    base_path = pathlib.Path(__file__).resolve().parents[1]  # App/
    services_path = base_path / "services"

    for service in services_path.iterdir():
        models_dir = service / "models"
        if not models_dir.is_dir():
            continue
        for file in models_dir.glob("*.py"):
            if file.name.startswith("_"):
                continue  # skip __init__.py and private files

            module_path = file.with_suffix("").relative_to(base_path).as_posix()
            module_name = f"app.{module_path.replace('/', '.')}"
            try:
                importlib.import_module(module_name)
            except Exception as e:
                print(f"Failed to import {module_name}: {e}")


# Import all models at module load
import_all_models()
