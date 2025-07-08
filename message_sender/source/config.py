from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    rabbitmq_host: str = Field(alias="RABBITMQ_HOST")
    rabbitmq_port: int = Field(alias="RABBITMQ_PORT")
    rabbitmq_user: str = Field(alias="RABBITMQ_DEFAULT_USER")
    rabbitmq_password: str = Field(alias="RABBITMQ_DEFAULT_PASS")

    api_key: str = Field(alias="API_KEY")

    @property
    def rabbitmq_url(self):
        return f"amqp://{self.rabbitmq_user}:{self.rabbitmq_password}@{self.rabbitmq_host}/"

    model_config = SettingsConfigDict(env_file=[".env", "../.env"], extra='allow')


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()
