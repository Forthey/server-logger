from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    secret_key: str = Field(alias="SECRET_KEY")
    ping_interval_seconds: int = Field(alias="PING_INTERVAL_SECONDS")

    main_host: str = Field(alias="MAIN_HOST")
    main_port: int = Field(alias="MAIN_PORT")

    @property
    def main_url(self):
        return f"http://{self.main_host}:{self.main_port}"

    model_config = SettingsConfigDict(env_file=[".env", "../.env"], extra='allow')


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
