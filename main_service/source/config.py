from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    port: int = Field(alias="MAIN_PORT")

    database_user: str = Field(alias="MAIN_POSTGRES_USER")
    database_password: str = Field(alias="MAIN_POSTGRES_PASSWORD")
    database_name: str = Field(alias="MAIN_POSTGRES_DB")
    database_host: str = Field(alias="MAIN_POSTGRES_HOST")
    database_port: int = Field(alias="MAIN_POSTGRES_PORT")

    sso_host: str = Field(alias="SSO_HOST")
    sso_cluster_host: str = Field(alias="SSO_CLUSTER_HOST")
    sso_port: int = Field(alias="SSO_PORT")

    @property
    def psycopg_url(self):
        return f"postgresql+psycopg://{self.database_user}:{self.database_password}@{self.database_host}:{self.database_port}/{self.database_name}"

    @property
    def sso_url(self):
        return f"http://{self.sso_cluster_host}:{self.sso_port}"

    model_config = SettingsConfigDict(env_file=[".env", "../.env"], extra='allow')


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
