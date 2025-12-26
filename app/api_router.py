import importlib
import pkgutil
from pathlib import Path

from fastapi import APIRouter

router = APIRouter()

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
                prefix="/internal",
                tags=["Internal"]
            )
    except Exception as e:
        print(f"❌ Failed to import internal router: {full_module_path} — {e}")

# 2. Load from services/<service>/apis/ or services/<service>/<subservice>/apis/
services_path = Path(__file__).parent / "services"
services_base_module = "app.services"


def find_apis_dirs(base_path: Path):
    for path in base_path.rglob("apis"):
        if path.is_dir():
            yield path


for apis_path in find_apis_dirs(services_path):
    service_folder = apis_path.parent
    relative_service_path = service_folder.relative_to(services_path)
    service_module_path = ".".join([services_base_module] + list(relative_service_path.parts))
    api_prefix = "/" + "/".join(relative_service_path.parts)
    parts = relative_service_path.parts
    tag_name = "/".join([parts[0].capitalize()] + list(parts[1:]))

    for _, module_name, _ in pkgutil.iter_modules([str(apis_path)]):
        full_module_path = f"{service_module_path}.apis.{module_name}"
        try:
            module = importlib.import_module(full_module_path)
            router_to_include: APIRouter | None = getattr(module, "router", None)
            if router_to_include:
                router.include_router(
                    router_to_include,
                    prefix=f"{api_prefix}",
                    tags=[tag_name]
                )
        except Exception as e:
            print(f"❌ Failed to import service router: {full_module_path} — {e}")


