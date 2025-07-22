# bin/console.py

import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.db.primary_db.engine import get_primary_session_for_cli

# Append project root to path

# --- Core Imports ---
# --- SQLAlchemy ---
from sqlalchemy import and_, delete, func, insert, or_, select, text, update

from app.core.autoload import auto_import_classes

# --- Optional helper queries (you can customize this) ---
from app.services.users.models.user import User


async def get_all_users():
    session = await get_primary_session_for_cli()
    result = await session.execute(select(User))
    return result.scalars().all()


async def find_user_by_email(email: str):
    session = await get_primary_session_for_cli()
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


# --- Banner for clarity ---
banner = """
[bold green]🚀 FastAPI Interactive Shell[/bold green]

[cyan]Preloaded:[/cyan]
• SQLAlchemy: [yellow]select, insert, update, delete, text[/yellow]
• DB: [green]get_session_for_cli()[/green]
• Async ready: [yellow]await[/yellow] support
• Models & Commands auto-loaded

[gray]Examples:[/gray]
• session = await get_session_for_cli()
• await get_all_users()
• await find_user_by_email("test@example.com")
"""


async def get_session_for_cli():
    async with get_primary_session_for_cli() as session:
        return session


def launch():
    import IPython
    from traitlets.config import Config

    cfg = Config()
    cfg.InteractiveShellApp.extensions = ['autoreload']
    cfg.InteractiveShellApp.exec_lines = ['%autoreload 2']
    # Automatically load classes from app/services/*
    base_package = "app.services"
    base_path = str(Path(__file__).resolve().parent.parent / "app" / "services")
    all_classes = auto_import_classes(base_package, base_path)

    user_ns = {
        # Asyncio + DB
        "asyncio": asyncio,
        "get_session_for_cli": get_session_for_cli,

        # SQLAlchemy
        "select": select,
        "insert": insert,
        "update": update,
        "delete": delete,
        "text": text,
        "func": func,
        "and_": and_,
        "or_": or_,

        # Helpers
        "get_all_users": get_all_users,
        "find_user_by_email": find_user_by_email,

        # Auto-imported models/commands/services
        **all_classes,
    }

    IPython.start_ipython(argv=[], user_ns=user_ns, banner1=banner)


if __name__ == "__main__":
    launch()
