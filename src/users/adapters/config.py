from pydantic import Field

from src.shared_kernel.adapters.config.base import BaseSettings


class UsersSettings(BaseSettings):
    """Параметры работы Inbox для домена tariffication."""

    hasher_time_cost: int = Field(
        alias='HASHER_TIME_COST',
        default=3,
        description='сколько проходов (раундов) выполняет Argon2. Линейно увеличивает время CPU.',
        ge=1,
    )
    hasher_memory_cost: int = Field(
        alias='HASHER_MEMORY_COST',
        default=65_536,
        description='сколько RAM нужно на одну попытку хэширования.',
        ge=1,
    )
    hasher_parallelism: int = Field(
        alias='HASHER_PARALLELISM',
        default=4,
        description='сколько независимых блоков памяти считается параллельно',
        ge=1,
    )
    hasher_hash_len: int = Field(
        alias='HASHER_HASH_LEN',
        default=32,
        description='сколько байт в самом хэше',
        ge=1,
    )
    hasher_salt_len: int = Field(
        alias='HASHER_SALT_LEN',
        default=16,
        description='размер случайной соли для каждого пароля',
        ge=1,
    )


class UsersOutboxSettings(BaseSettings):
    """Параметры работы Outbox для домена users."""

    chunk_size: int = Field(default=50, ge=1, alias='USERS_OUTBOX_CHUNK_SIZE')
    idle_timeout_ms: int = Field(default=1000, ge=0, alias='USERS_OUTBOX_IDLE_TIMEOUT_MS')
    idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='USERS_OUTBOX_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    failed_chunk_size: int = Field(default=50, ge=1, alias='USERS_OUTBOX_FAILED_CHUNK_SIZE')
    failed_idle_timeout_ms: int = Field(default=1000, ge=0, alias='USERS_OUTBOX_FAILED_IDLE_TIMEOUT_MS')
    failed_idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='USERS_OUTBOX_FAILED_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    max_retries: int = Field(default=5, ge=0, alias='USERS_OUTBOX_MAX_RETRIES')
