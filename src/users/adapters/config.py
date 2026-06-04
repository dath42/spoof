from pydantic import Field

from src.shared_kernel.adapters.config.base import BaseSettings


class UsersSettings(BaseSettings):
    """Параметры работы Inbox для домена users."""

    is_digital_profile_mock_enabled: bool = Field(
        alias='IS_DIGITAL_PROFILE_MOCK_ENABLED',
        default=False,
        description='Включён ли мок авторизации через цифровой профиль',
    )
    digital_profile_mock_response: str = Field(
        alias='DIGITAL_PROFILE_MOCK_RESPONSE',
        default='',
        description='json ответ мока цифрового профиля',
    )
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
    digital_profile_result_url: str = Field(
        default='',
        description='URL для получения созданного Цифрового профиля',
        alias='DIGITAL_PROFILE_RESULT_URL',
    )
    digital_profile_secret: str = Field(default='', alias='DIGITAL_PROFILE_SECRET')
    digital_profile_client_id: str = Field(
        default='86c2b4c4-c1c5-438b-baec-b9018bcb427a',
        alias='DIGITAL_PROFILE_CLIENT_ID',
    )
    digital_profile_session_timeout: int = Field(
        default=5,
        description='Таймаут запросов к цифровому профилю',
        alias='DIGITAL_PROFILE_SESSION_TIMEOUT',
    )
    base_site_url: str = Field(default='https://logistics.xyz/', alias='BASE_SITE_URL')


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
