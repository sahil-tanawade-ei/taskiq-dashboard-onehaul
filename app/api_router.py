import importlib
import pkgutil
from pathlib import Path

from fastapi import APIRouter

router = APIRouter()

# Base path to all services
services_dir = Path(__file__).parent / "services"

# Iterate over each service directory containing an 'apis' subdirectory
for service_path in services_dir.iterdir():
    apis_path = service_path / "apis"

    # Only process directories that contain an 'apis' subdirectory
    if not service_path.is_dir() or not apis_path.is_dir():
        continue

    # Import each module in apis/ folder
    for _, module_name, _ in pkgutil.iter_modules([str(apis_path)]):
        service = service_path.name
        full_module_path = f"app.services.{service}.apis.{module_name}"
        module = importlib.import_module(full_module_path)

        # If module defines `router`, include it
        router_to_include: APIRouter | None = getattr(module, "router", None)
        if router_to_include:
            router.include_router(
                router_to_include,
                prefix=f"/{service}",
                tags=[service]
            )