from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    port: int = Field(alias="AGENT_PROCESSOR_PORT")

    database_user: str = Field(alias="MAIN_POSTGRES_USER")
    database_password: str = Field(alias="MAIN_POSTGRES_PASSWORD")
    database_name: str = Field(alias="MAIN_POSTGRES_DB")
    database_host: str = Field(alias="MAIN_POSTGRES_HOST")
    database_port: int = Field(alias="MAIN_POSTGRES_PORT")

    sso_cluster_host: str = Field(alias="SSO_CLUSTER_HOST")
    sso_port: int = Field(alias="SSO_PORT")

    rabbitmq_host: str = Field(alias="RABBITMQ_HOST")
    rabbitmq_port: int = Field(alias="RABBITMQ_PORT")
    rabbitmq_user: str = Field(alias="RABBITMQ_DEFAULT_USER")
    rabbitmq_password: str = Field(alias="RABBITMQ_DEFAULT_PASS")

    audit_fetch_interval_seconds: int = Field(alias="AUDIT_FETCH_INTERVAL_SECONDS")

    access_secret_key: str = Field(alias="ACCESS_SECRET_KEY")

    @property
    def psycopg_url(self):
        return f"postgresql+psycopg://{self.database_user}:{self.database_password}@{self.database_host}:{self.database_port}/{self.database_name}"

    @property
    def rabbitmq_url(self):
        return f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}@{self.rabbitmq_host}/"

    @property
    def sso_url(self):
        return f"http://{self.sso_cluster_host}:{self.sso_port}"

    model_config = SettingsConfigDict(env_file=[".env", "../.env"], extra='allow')


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
