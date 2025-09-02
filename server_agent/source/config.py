from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    secret_key: str = Field(alias="SECRET_KEY")
    alias: str = Field(alias="ALIAS")
    logs_root_dir: str = Field(alias="LOGS_ROOT_DIR")

    agent_processor_host: str = Field(alias="AGENT_PROCESSOR_HOST")
    agent_processor_port: int = Field(alias="AGENT_PROCESSOR_PORT")

    @property
    def processor_url(self):
        return f"{self.agent_processor_host}:{self.agent_processor_port}"

    model_config = SettingsConfigDict(env_file=[".env"], extra='allow')


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
