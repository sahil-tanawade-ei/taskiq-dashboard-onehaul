import os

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

    REDIS_URL: str = Field(None, alias="REDIS_URL")
    EXPIRE_IN_SECONDS: int | None = Field(None, alias="EXPIRE_IN_SECONDS")
    CELERY_BROKER_URL: str = Field(None, alias="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND_URL: str = Field(None, alias="CELERY_RESULT_BACKEND_URL")

    @computed_field
    @property
    def url(self) -> str:
        return self.REDIS_URL

    @property
    def celery_result_backend_url(self) -> str:
        return self.CELERY_RESULT_BACKEND_URL

    @property
    def celery_broker_url(self) -> str:
        return self.CELERY_BROKER_URL


class CelerySettings(BaseSettings):
    model_config = get_base_config()

    CELERY_FLOWER_USERNAME: str = Field(..., alias="CELERY_FLOWER_USERNAME")
    CELERY_FLOWER_PASSWORD: str = Field(..., alias="CELERY_RESULT_BACKEND")


class R2Settings(BaseSettings):
    model_config = get_base_config()

    R2_COMMON_BUCKET: str = Field(..., alias="CLOUDFLARE_R2_COMMON_BUCKET")
    R2_TENANT_BUCKET_PREFIX: str = Field(..., alias="CLOUDFLARE_R2_TENANT_BUCKET_PREFIX")
    R2_END_POINT_URL: str = Field(..., alias="CLOUDFLARE_R2_END_POINT_URL")
    R2_ACCESS_KEY_ID: str = Field(..., alias="CLOUDFLARE_R2_ACCESS_KEY_ID")
    R2_SECRET_ACCESS_KEY: str = Field(..., alias="CLOUDFLARE_R2_SECRET_ACCESS_KEY")
    R2_COMMON_BUCKET_CDN_URL: str = Field(..., alias="CLOUDFLARE_R2_COMMON_BUCKET_CDN_URL")
    R2_TENANT_CDN_SUFFIX: str = Field(..., alias="CLOUDFLARE_R2_TENANT_CDN_SUFFIX")


class NovuSettings(BaseSettings):
    model_config = get_base_config()

    NOVU_APP_ID: str = Field(..., alias="NOVU_APP_ID")
    NOVU_SECRET_KEY: str = Field(..., alias="NOVU_SECRET_KEY")
    NOVU_API_URL: str = Field(..., alias="NOVU_API_URL")


class MicrosoftSettings(BaseSettings):
    model_config = get_base_config()

    MS_CLIENT_ID: str = Field(..., alias="MS_CLIENT_ID")
    MS_CLIENT_SECRET: str = Field(..., alias="MS_CLIENT_SECRET")
    MS_REDIRECT_URI: str = Field(..., alias="MS_REDIRECT_URI")


class AdminServiceSettings(BaseSettings):
    model_config = get_base_config()

    BASE_URL: str = Field(..., alias="ADMIN_SERVICE_URL")
    SECRET_KEY: str | None = Field(..., alias="ADMIN_SERVICE_SECRET_KEY")


class TaskiqDashboardSettings(BaseSettings):
    model_config = get_base_config()

    ENABLED: bool = Field(True, alias="TASKIQ_DASHBOARD_ENABLED")
    API_TOKEN: str = Field("supersecret", alias="TASKIQ_DASHBOARD_API_TOKEN")
    URL: str = Field("http://localhost:8001", alias="TASKIQ_DASHBOARD_URL")
    HOST: str = Field("0.0.0.0", alias="TASKIQ_DASHBOARD_HOST")
    PORT: int = Field(8001, alias="TASKIQ_DASHBOARD_PORT")
    STORAGE_TYPE: str = Field("postgresql", alias="TASKIQ_DASHBOARD_STORAGE_TYPE")
    DATABASE_DSN: str | None = Field(None, alias="TASKIQ_DASHBOARD_DATABASE_DSN")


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
        self._r2 = None
        self._novu = None
        self._microsoft = None
        self._admin_service = None
        self._taskiq_dashboard = None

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

    @property
    def r2(self) -> R2Settings:
        """Lazy-loaded R2 settings"""
        if self._r2 is None:
            self._r2 = R2Settings()
        return self._r2

    @property
    def novu(self) -> NovuSettings:
        """Lazy-loaded Novu settings"""
        if self._novu is None:
            self._novu = NovuSettings()
        return self._novu

    @property
    def microsoft(self) -> MicrosoftSettings:
        """Lazy-loaded Microsoft settings"""
        if self._microsoft is None:
            self._microsoft = MicrosoftSettings()
        return self._microsoft

    @property
    def admin_service(self) -> AdminServiceSettings:
        """Lazy-loaded Admin Service settings"""
        if self._admin_service is None:
            self._admin_service = AdminServiceSettings()
        return self._admin_service

    @property
    def taskiq_dashboard(self) -> TaskiqDashboardSettings:
        """Lazy-loaded Taskiq Dashboard settings"""
        if self._taskiq_dashboard is None:
            self._taskiq_dashboard = TaskiqDashboardSettings()
        return self._taskiq_dashboard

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
    def is_staging(self) -> bool:
        return self.ENVIRONMENT.lower() == "staging"

    @computed_field
    @property
    def is_testing(self) -> bool:
        return self.ENVIRONMENT.lower() == "testing"


# Global settings instance
settings = Settings()
