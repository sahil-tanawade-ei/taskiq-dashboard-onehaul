from pathlib import Path

import yaml


class DBConfig:
    def __init__(self, config_path: str = "database.yml"):
        with open(Path(config_path)) as f:
            database_config = yaml.safe_load(f)

            self.primary_db = database_config.get("primary_db", {})
            self.utility_db = database_config.get("utility_db", {})

    def primary_db_url(self) -> str:
        db = self.primary_db
        return f"postgresql+asyncpg://{db.get('db_user')}:{db.get('db_password')}@{db.get('db_host')}:{db.get('db_port')}/{db.get('db_name')}"

    def utility_db_url(self) -> str:
        db = self.utility_db
        return f"postgresql+asyncpg://{db.get('db_user')}:{db.get('db_password')}@{db.get('db_host')}:{db.get('db_port')}/{db.get('db_name')}"


db_config = DBConfig()
