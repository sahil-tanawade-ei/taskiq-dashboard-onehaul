from pathlib import Path
import os
from typing import Optional

import yaml


class DBConfig:

    def __init__(self, config_path: str = "database.yml", tenant: Optional[str] = None):
        self.config_path = Path(config_path)
        if not self.config_path.exists():
            raise FileNotFoundError(f"Database config not found at {self.config_path}")

        with open(self.config_path) as f:
            database_config = yaml.safe_load(f) or {}

        self._raw = database_config
        self.tenant = None
        self.set_tenant(tenant)

    def set_tenant(self, tenant: Optional[str]):
        self.tenant = tenant
        if tenant:
            self.primary_db = self._raw.get(f"{tenant}_primary_db") or self._raw.get("primary_db") or {}
            self.utility_db = self._raw.get(f"{tenant}_utility_db") or self._raw.get("utility_db") or {}
        else:
            self.primary_db = self._raw.get("primary_db", {})
            self.utility_db = self._raw.get("utility_db", {})

    def _format_url(self, db: dict) -> str:
        if not db:
            raise ValueError("Database configuration is empty or missing for the selected tenant")

        user = db.get("db_user")
        password = db.get("db_password")
        host = db.get("db_host")
        port = db.get("db_port") or 5432
        name = db.get("db_name")

        if not all([user, password, host, name]):
            missing = [k for k in ("db_user", "db_password", "db_host", "db_name") if not db.get(k)]
            raise ValueError(f"Incomplete database configuration, missing: {', '.join(missing)}")

        return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{name}"

    def primary_db_url(self) -> str:
        return self._format_url(self.primary_db)

    def utility_db_url(self) -> str:
        return self._format_url(self.utility_db)


_env_tenant = os.getenv("DB_TENANT") or os.getenv("TENANT")
db_config = DBConfig(tenant=_env_tenant)
