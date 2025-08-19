from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.model_importer import import_all_models
from app.db.config import db_config
from app.db.primary_db.base import BasePrimary

# Import all models so Alembic can detect them
import_all_models()

# Alembic Config object
config = context.config

# Convert async URL to sync for Alembic
sync_url = db_config.primary_db_url().replace("+asyncpg", "+psycopg2")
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
    target_tables = {t.strip() for t in cmd_opts["tables"].split(",") if t.strip()}

def include_object(object, name, type_, reflected, compare_to):
    """Filter objects during autogenerate based on --x tables arg."""
    if not target_tables:
        return True

    if type_ == "table":
        return name in target_tables

    if type_ in ("index", "unique_constraint", "foreign_key_constraint", "check_constraint"):
        if hasattr(object, "table"):
            return object.table.name in target_tables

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
