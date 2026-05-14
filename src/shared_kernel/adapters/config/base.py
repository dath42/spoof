from pydantic_settings import BaseSettings as PydanticBaseSettings
from pydantic_settings import SettingsConfigDict

from src.shared_kernel.application.config import Config


class BaseSettings(PydanticBaseSettings):
    """Базовый класс для настроек"""

    model_config = SettingsConfigDict(
        env_file='.env',
        case_sensitive=False,
        extra='ignore',
    )

    def to_config(self) -> Config: ...
