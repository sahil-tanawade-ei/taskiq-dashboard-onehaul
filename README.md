# Project Setup and Commands Explanation

This document explains the commands listed in `setup.txt` for setting up and managing the project.

## Python Environment and Dependencies

- `brew install python@3.13.0` : Installs Python version 3.13.0 using Homebrew.

- `python3 -m venv venv`: Creates a new Python virtual environment named `venv`.

- `pip install pip-tools`: Installs `pip-tools`, a set of tools to keep your pinned dependencies fresh.

- `pip-compile requirements-dev.in` : Compiles the `requirements-dev.in` file into a `requirements-dev.txt` file,
  resolving dependencies.

- `on production: pip-compile requirements.in`: Compiles the `requirements.in` file into a `requirements.txt` file for
  production, resolving dependencies.

- for dev dependencies: `pip-sync requirements-dev.txt`: Installs development dependencies from `requirements-dev.txt`.

- `on production: pip-sync requirements-dev.txt`: Installs all dependencies listed in `requirements.txt`.

## Database Setup

- `psql -U admin_user -d onehaul-admindb`: Connects to the PostgreSQL database `onehaul-admindb` as user `admin_user`.
- `GRANT ALL ON SCHEMA public TO admin_user;`: Grants all privileges on the `public` schema to `admin_user`.
- `GRANT CREATE ON SCHEMA public TO admin_user;`: Grants create privileges on the `public` schema to `admin_user`.

## Database Migrations

- `alembic -c app/alembic/primary.ini revision --autogenerate -m "your migration file name`: For Specific Database

## Ruff checks

- `ruff check .`: Runs `ruff`, a linter and formatter, to check the code in the current directory for style issues.
- `ruff format .`: Formats the code in the current directory using `ruff`.
- `ruff check . --fix`: Runs `ruff` to check and automatically fix style issues in the code.

## Task Queue (Celery)

- `celery -A celery_worker.celery_app worker --loglevel=info`: Starts a Celery worker with info log level.
- `celery -A celery_worker.celery_app flower --port=5555 --basic_auth=admin:secret`: Starts Flower, a web-based tool for
  monitoring Celery, on port 5555 with basic authentication.
- `celery -A celery_worker.celery_app worker --loglevel=info -Q default`: Starts a Celery worker listening to the
  `default` queue.

## Debugging

- `import ipdb; ipdb.set_trace()`: Sets a breakpoint using `ipdb` for interactive debugging.

---
This guide helps you understand and use the commands for project setup, database management, migrations, task queue, and
debugging.
