from __future__ import annotations

from typing import TYPE_CHECKING, Literal
from urllib.parse import quote

import aio_pika
from pydantic import BaseModel, Field, computed_field, field_validator

from src.tariffication.adapters.config import (
    TarifficationDictionariesSettings,
    TarifficationInboxSettings,
    TarifficationOutboxSettings,
)
from src.users.adapters.config import UsersOutboxSettings, UsersSettings


if TYPE_CHECKING:
    from aio_pika import ExchangeType as AioPikaExchangeType

from src.shared_kernel.adapters.config.base import BaseSettings


OutboxRmqExchangeType = Literal['direct', 'fanout', 'headers', 'topic']


class AppSettings(BaseSettings):
    """Общие параметры приложения"""

    env: str = Field(default='dev', alias='CURRENT_ENV')
    debug: bool = Field(default=False, alias='DEBUG')


class APISettings(BaseSettings):
    """Параметры API"""

    name: str = Field(default='API ТН Логистика', alias='API_NAME')
    version: str = Field(default='v1', alias='API_VERSION')
    description: str = Field(default='REST API для работы с сервисом ТН Логистика', alias='API_DESCRIPTION')
    openapi_version: str = Field(default='3.1.0', alias='API_OPENAPI_VERSION')
    root_path: str = Field(default='/be/api', alias='API_ROOT_PATH')
    allow_origins: list[str] = Field(default=['*'], alias='API_ALLOW_ORIGINS')
    allow_methods: list[str] = Field(
        default=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        alias='API_ALLOW_METHODS',
    )
    allow_headers: list[str] = Field(default=['*'], alias='API_ALLOW_HEADERS')
    allow_credentials: bool = Field(default=False, alias='API_ALLOW_CREDENTIALS')
    expose_headers: list[str] = Field(
        default=['content-disposition', 'date', 'x-correlation-id', 'x-trace-id'],
        alias='API_EXPOSE_HEADERS',
    )


class DatabaseSettings(BaseSettings):
    """Подключение к БД."""

    user: str = Field(default=..., alias='POSTGRES_USER')
    password: str = Field(default=..., alias='POSTGRES_PASSWORD')
    db: str = Field(default=..., alias='POSTGRES_DB')
    host: str = Field(default=..., alias='POSTGRES_HOST')
    port: str = Field(default=..., alias='POSTGRES_PORT')

    pool_size: int = Field(default=5, ge=1, alias='POSTGRES_POOL_SIZE')
    max_overflow: int = Field(default=10, ge=0, alias='POSTGRES_MAX_OVERFLOW')
    pool_recycle: int = Field(default=3600, ge=-1, alias='POSTGRES_POOL_RECYCLE')
    pool_pre_ping: bool = Field(default=True, alias='POSTGRES_POOL_PRE_PING')
    pool_timeout: float = Field(default=30.0, ge=0, alias='POSTGRES_POOL_TIMEOUT')
    echo: bool = Field(default=False, alias='POSTGRES_ECHO')

    connect_max_attempts: int = Field(default=5, ge=1, alias='POSTGRES_RETRY_MAX_ATTEMPTS')
    retry_wait_min_s: float = Field(default=1.0, ge=0, alias='POSTGRES_RETRY_INITIAL_DELAY')
    retry_wait_max_s: float = Field(default=30.0, ge=0, alias='POSTGRES_RETRY_MAX_DELAY')
    retry_multiplier: float = Field(default=1.0, gt=0, alias='POSTGRES_RETRY_MULTIPLIER')

    def _get_base_dsn(self) -> str:
        return f'{self.user}:{self.password}@{self.host}:{self.port}/{self.db}'

    @computed_field
    @property
    def dsn(self) -> str:
        return f'postgresql+asyncpg://{self._get_base_dsn()}'

    @computed_field
    @property
    def sync_dsn(self) -> str:
        return f'postgresql+psycopg://{self._get_base_dsn()}'


class LoggingSettings(BaseSettings):
    """Параметры логирования."""

    max_rest_logging_value_length: int = Field(
        default=50,
        alias='MAX_REST_LOGGING_VALUE_LENGTH',
    )
    max_log_part_length: int = Field(
        default=100_000,
        alias='MAX_LOG_PART_LENGTH',
    )


class RabbitMQSettings(BaseSettings):
    """Параметры подключения к RabbitMQ (учётные данные, хост, vhost, TLS, heartbeat → broker_url)."""

    user: str = Field(default='guest', alias='RABBITMQ_DEFAULT_USER')
    password: str = Field(default='guest', alias='RABBITMQ_DEFAULT_PASS')
    host: str = Field(default='127.0.0.1', alias='RABBITMQ_HOST')
    port: int = Field(default=5672, alias='RABBITMQ_PORT')
    vhost: str = Field(default='/', alias='RABBITMQ_VHOST')
    ssl: bool = Field(default=False, alias='RABBITMQ_SSL')
    heartbeat: int = Field(default=60, ge=0, alias='RABBITMQ_HEARTBEAT')
    exchange_name: str = Field(default='logistics.outbox', alias='RABBITMQ_EXCHANGE_NAME')
    exchange_type: OutboxRmqExchangeType = Field(default='topic', alias='RABBITMQ_EXCHANGE_TYPE')
    exchange_durable: bool = Field(default=True, alias='RABBITMQ_EXCHANGE_DURABLE')

    @field_validator('exchange_type', mode='before')
    @classmethod
    def _normalize_exchange_type(cls, v: object) -> object:
        if isinstance(v, str):
            return v.lower().strip()
        return v

    def aio_pika_exchange_type(self) -> AioPikaExchangeType:
        """Тип exchange для aio_pika.ExchangeType (ленивый импорт aio_pika)."""
        mapping: dict[OutboxRmqExchangeType, aio_pika.ExchangeType] = {
            'direct': aio_pika.ExchangeType.DIRECT,
            'fanout': aio_pika.ExchangeType.FANOUT,
            'headers': aio_pika.ExchangeType.HEADERS,
            'topic': aio_pika.ExchangeType.TOPIC,
        }
        return mapping[self.exchange_type]

    @staticmethod
    def _amqp_vhost_path(vhost: str) -> str:
        v = (vhost or '/').strip()
        if v in ('/', ''):
            return '/%2F'
        return '/' + quote(v, safe='')

    @computed_field
    @property
    def broker_url(self) -> str:
        scheme = 'amqps' if self.ssl else 'amqp'
        user = quote(self.user, safe='')
        password = quote(self.password, safe='')
        path = self._amqp_vhost_path(self.vhost)
        base = f'{scheme}://{user}:{password}@{self.host}:{self.port}{path}'
        if self.heartbeat > 0:
            return f'{base}?heartbeat={self.heartbeat}'
        return base


class AdminSiteSettings(BaseSettings):
    """Параметры административной панели"""

    admin_root_path: str = Field(default='/be/admin', alias='ADMIN_ROOT_PATH')
    admin_api_prefix: str = Field(default='/', alias='ADMIN_API_PREFIX')
    admin_trusted_hosts: list[str] = Field(default=['*'], alias='ADMIN_TRUSTED_HOSTS')
    admin_title: str = Field(default='ТН Логистика. Админ', alias='ADMIN_TITLE')
    admin_default_pass: str = Field(alias='ADMIN_DEFAULT_PASS')
    admin_default_email: str = Field(alias='ADMIN_DEFAULT_EMAIL')


class Settings(BaseModel):
    app: AppSettings = AppSettings()
    api: APISettings = APISettings()
    admin_site: AdminSiteSettings = AdminSiteSettings()
    db: DatabaseSettings = DatabaseSettings()
    logging: LoggingSettings = LoggingSettings()
    rmq: RabbitMQSettings = RabbitMQSettings()
    tariffication_inbox: TarifficationInboxSettings = TarifficationInboxSettings()
    tariffication_outbox: TarifficationOutboxSettings = TarifficationOutboxSettings()
    tariffication_dictionaries: TarifficationDictionariesSettings = TarifficationDictionariesSettings()
    users: UsersSettings = UsersSettings()
    users_outbox: UsersOutboxSettings = UsersOutboxSettings()


settings = Settings()
