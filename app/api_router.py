import importlib
import pkgutil
import os
from fastapi import APIRouter

router = APIRouter()

# Base path to all services
services_dir = os.path.join(os.path.dirname(__file__), "services")

# Iterate over each service directory containing a 'routers' subdirectory
for service in filter(lambda d: os.path.isdir(os.path.join(services_dir, d, "routers")), os.listdir(services_dir)):
    apis_path = os.path.join(services_dir, service, "routers")

    # Import each module in routers/ folder
    for _, module_name, _ in pkgutil.iter_modules([apis_path]):
        full_module_path = f"app.services.{service}.routers.{module_name}"
        module = importlib.import_module(full_module_path)

        # If module defines `router`, include it
        router_to_include = getattr(module, "router", None)
        if router_to_include:
            router.include_router(
                router_to_include,
                prefix=f"/{service}",
                tags=[service]
            )