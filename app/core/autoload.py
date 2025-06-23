import importlib
import inspect
import os
from pathlib import Path


def auto_import_classes(base_package: str, base_path: str) -> dict:
    """
    Recursively import all modules under base_package and extract their top-level classes.
    :param base_package: e.g., 'app.services'
    :param base_path: e.g., path to services folder
    :return: dict of {ClassName: Class}
    """
    all_classes = {}
    base_path_obj = Path(base_path)

    for root, _dirs, files in os.walk(base_path):
        for filename in files:
            if filename.endswith(".py") and not filename.startswith("__"):
                file_path = Path(root) / filename
                module_path = file_path.relative_to(base_path_obj).with_suffix("")
                module_name = str(module_path).replace(os.sep, ".")
                full_module = f"{base_package}.{module_name}"

                try:
                    module = importlib.import_module(full_module)
                except Exception as e:
                    print(f"[skip] {full_module} => {e}")
                    continue

                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if inspect.isclass(attr) and attr.__module__ == module.__name__:
                        all_classes[attr.__name__] = attr

    return all_classes