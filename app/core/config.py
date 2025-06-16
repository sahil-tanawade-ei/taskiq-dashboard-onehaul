import os
from typing import Optional
from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


def get_env_file() -> str:
    """Get environment file based on ENVIRONMENT variable"""
    env = os.getenv('ENVIRONMENT', 'development')
    return f".env.{env}"


def get_base_config() -> SettingsConfigDict:
    """Get common settings configuration"""
    return SettingsConfigDict(
        env_file=get_env_file(),
        env_file_encoding='utf-8',
        case_sensitive=True,
        extra='ignore'
    )


class JWTSettings(BaseSettings):
    model_config = get_base_config()

    SECRET_KEY: str = Field(..., alias="JWT_SECRET_KEY")
    ALGORITHM: str = Field("HS256", alias="JWT_ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(30, alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")


class DatabaseSettings(BaseSettings):
    model_config = get_base_config()

    HOST: str = Field(..., alias="DB_HOST")
    PORT: int = Field(5432, alias="DB_PORT")
    NAME: str = Field(..., alias="DB_NAME")
    USER: str = Field(..., alias="DB_USER")
    PASSWORD: str = Field(..., alias="DB_PASSWORD")

    @computed_field
    @property
    def url(self) -> str:
        return f"postgresql+asyncpg://{self.USER}:{self.PASSWORD}@{self.HOST}:{self.PORT}/{self.NAME}"


class RedisSettings(BaseSettings):
    model_config = get_base_config()

    HOST: str = Field("localhost", alias="REDIS_HOST")
    PORT: int = Field(6379, alias="REDIS_PORT")
    DB: int = Field(0, alias="REDIS_DB")
    PASSWORD: Optional[str] = Field(None, alias="REDIS_PASSWORD")
    EXPIRE_IN_SECONDS: Optional[int] = Field(None, alias="EXPIRE_IN_SECONDS")

    @computed_field
    @property
    def url(self) -> str:
        auth = f":{self.PASSWORD}@" if self.PASSWORD else ""
        return f"redis://{auth}{self.HOST}:{self.PORT}/{self.DB}"


class Settings(BaseSettings):
    model_config = get_base_config()

    # Application settings
    APP_NAME: str = Field("OneHaul", alias="APP_NAME")
    VERSION: str = Field("1.0.0", alias="APP_VERSION")
    ENVIRONMENT: str = Field("development", alias="ENVIRONMENT")
    DEBUG: bool = Field(False, alias="DEBUG")
    HOST: str = Field("0.0.0.0", alias="HOST")
    PORT: int = Field(8000, alias="PORT")

    # Initialize sub-settings
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._database = None
        self._redis = None
        self._jwt = None

    @property
    def database(self) -> DatabaseSettings:
        """Lazy-loaded database settings"""
        if self._database is None:
            self._database = DatabaseSettings()
        return self._database

    @property
    def redis(self) -> RedisSettings:
        """Lazy-loaded Redis settings"""
        if self._redis is None:
            self._redis = RedisSettings()
        return self._redis

    @property
    def jwt(self) -> JWTSettings:
        """Lazy-loaded JWT settings"""
        if self._jwt is None:
            self._jwt = JWTSettings()
        return self._jwt

    @computed_field
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT.lower() == "development"

    @computed_field
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    @computed_field
    @property
    def is_testing(self) -> bool:
        return self.ENVIRONMENT.lower() == "testing"


# Global settings instance
settings = Settings()
