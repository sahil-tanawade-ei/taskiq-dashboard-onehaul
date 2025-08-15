import asyncio
import sys
from pathlib import Path

from sqlalchemy import delete, insert, text, update
from sqlalchemy.future import select

from utility_app.core.model_importer import import_all_models

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.core.autoload import auto_import_classes
from app.db.primary_db.engine import get_primary_db_session
from app.extensions.base_repository import BaseRepository

# Add project root to sys.path

# --- Banner for clarity ---
banner = """
[bold green]🚀 FastAPI Interactive Shell[/bold green]

[cyan]Preloaded:[/cyan]
• SQLAlchemy: [yellow]select, insert, update, delete, text[/yellow]
• DB Session: [green]get_session_for_cli()[/green]
• Async ready: [yellow]await[/yellow] support
• Models & Commands auto-loaded
"""


# Create an async-compatible DB session for CLI usage
async def get_session_for_cli():
    async with get_primary_db_session() as session:
        return session


def launch():
    import IPython
    from traitlets.config import Config

    cfg = Config()
    cfg.InteractiveShellApp.extensions = ['autoreload']
    cfg.InteractiveShellApp.exec_lines = ['%autoreload 2']

    # Auto-import models, commands, services, etc.
    base_package = "app.services"
    base_path = str(Path(__file__).resolve().parent.parent / "app" / "services")
    all_classes = auto_import_classes(base_package, base_path)

    # Namespace for IPython shell
    user_ns = {
        "asyncio": asyncio,
        "base_repo": BaseRepository,
        "get_session_for_cli": get_session_for_cli,
        "Select": select,
        "Insert": insert,
        "Update": update,
        "Delete": delete,
        "Text": text,
        **all_classes,
        "import_all_models": import_all_models(),
    }

    IPython.start_ipython(argv=[], user_ns=user_ns, banner1=banner, config=cfg)


if __name__ == "__main__":
    launch()
