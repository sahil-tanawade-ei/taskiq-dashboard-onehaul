from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.model_importer import import_all_models

# project_root = pathlib.Path(__file__).resolve().parents[3]
# sys.path.append(str(project_root))
from app.db.config import db_config
from app.db.primary_db.base import BasePrimary

import_all_models()

# Convert async URL to sync for Alembic
sync_url = db_config.primary_db_url().replace("+asyncpg", "+psycopg2")

config = context.config

config.set_main_option("sqlalchemy.url", sync_url)

if config.config_file_name:
    fileConfig(config.config_file_name)

target_metadata = BasePrimary.metadata


def run_migrations_offline():
    context.configure(
        url=sync_url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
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
        )
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
