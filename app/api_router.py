import importlib
import pkgutil
from pathlib import Path
from fastapi import APIRouter

router = APIRouter()

# 1. Load from internal/apis/
internal_apis_path = Path(__file__).parent / "internal" / "apis"
internal_base_module = "app.internal.apis"

for _, module_name, _ in pkgutil.iter_modules([str(internal_apis_path)]):
    full_module_path = f"{internal_base_module}.{module_name}"
    try:
        module = importlib.import_module(full_module_path)
        router_to_include: APIRouter | None = getattr(module, "router", None)
        if router_to_include:
            router.include_router(
                router_to_include,
                prefix=f"/internal/{module_name}",
                tags=[f"internal-{module_name}"]
            )
    except Exception as e:
        print(f"❌ Failed to import internal router: {full_module_path} — {e}")

# 2. Load from services/<service>/apis/
services_path = Path(__file__).parent / "services"
services_base_module = "app.services"

for service_dir in services_path.iterdir():
    apis_path = service_dir / "apis"
    if not service_dir.is_dir() or not apis_path.is_dir():
        continue

    service_name = service_dir.name
    for _, module_name, _ in pkgutil.iter_modules([str(apis_path)]):
        full_module_path = f"{services_base_module}.{service_name}.apis.{module_name}"
        try:
            module = importlib.import_module(full_module_path)
            router_to_include: APIRouter | None = getattr(module, "router", None)
            if router_to_include:
                router.include_router(
                    router_to_include,
                    prefix=f"/{service_name}/{module_name}",
                    tags=[f"{service_name}-{module_name}"]
                )
        except Exception as e:
            print(f"❌ Failed to import service router: {full_module_path} — {e}")
