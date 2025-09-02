from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    port: int = Field(alias="SSO_PORT")

    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(alias="JWT_ALGORITHM")
    jwt_access_token_expires_minutes: int = Field(alias="JWT_ACCESS_TOKEN_EXPIRES_MINUTES")
    jwt_refresh_token_expires_minutes: int = Field(alias="JWT_REFRESH_TOKEN_EXPIRES_MINUTES")

    database_user: str = Field(alias="SSO_POSTGRES_USER")
    database_password: str = Field(alias="SSO_POSTGRES_PASSWORD")
    database_name: str = Field(alias="SSO_POSTGRES_DB")
    database_host: str = Field(alias="SSO_POSTGRES_HOST")
    database_port: int = Field(alias="SSO_POSTGRES_PORT")

    main_service_port: int = Field(alias="MAIN_PORT")

    root_password: str = Field(alias="ROOT_PASSWORD")

    @property
    def psycopg_url(self):
        return f"postgresql+psycopg://{self.database_user}:{self.database_password}@{self.database_host}:{self.database_port}/{self.database_name}"

    model_config = SettingsConfigDict(env_file=[".env", "../.env"], extra='allow')


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
