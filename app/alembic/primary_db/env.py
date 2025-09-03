from logging.config import fileConfig
from typing import Literal

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.sql.schema import SchemaItem

from app.core.model_importer import import_all_models
from app.db.config import db_config
from app.db.primary_db.base import BasePrimary

# Import all models so Alembic can detect them
import_all_models()

# Alembic Config object
config = context.config

# Convert async URL to sync for Alembic
sync_url = db_config.primary_db_url().replace("+asyncpg", "+psycopg2").replace(":6432", ":5432")
# sync_url = db_config.primary_db_url().replace("+asyncpg", "+psycopg2")
config.set_main_option("sqlalchemy.url", sync_url)

# Configure logging
if config.config_file_name:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate
target_metadata = BasePrimary.metadata

# Optional: filter tables via `alembic revision --autogenerate -x tables=table1,table2`
cmd_opts = context.get_x_argument(as_dictionary=True)
target_tables = None
if "tables" in cmd_opts:
    target_tables = {t.strip().lower() for t in cmd_opts["tables"].split(",") if t.strip()}


def include_object(
        obj: SchemaItem, name: str | None,
        type_: Literal[
            "schema", "table", "column", "index", "unique_constraint", "foreign_key_constraint", "check_constraint"
        ],
        reflected: bool, compare_to: SchemaItem | None,
) -> bool | None:
    if not target_tables:
        return True

    name = name.lower() if name else None
    table_name: str | None = None

    if type_ == "table":
        table_name = name
    else:
        table = getattr(obj, "table", None)
        if table is not None:
            table_name = getattr(table, "name", None)

        if table_name is None and compare_to is not None:
            table = getattr(compare_to, "table", None)
            if table is not None:
                table_name = getattr(table, "name", None)

    if table_name and table_name.lower() in target_tables:
        return True

    return False


def run_migrations_offline():
    """Run migrations in 'offline' mode."""
    context.configure(
        url=sync_url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        include_object=include_object,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            include_object=include_object,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
