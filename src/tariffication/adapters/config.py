from pydantic import Field

from src.shared_kernel.adapters.config.base import BaseSettings


class TarifficationInboxSettings(BaseSettings):
    """Параметры работы Inbox для домена tariffication."""

    chunk_size: int = Field(default=50, ge=1, alias='TARIFFICATION_SUBSCRIBERS_CHUNK_SIZE')
    idle_timeout_ms: int = Field(default=1000, ge=0, alias='TARIFFICATION_SUBSCRIBERS_IDLE_TIMEOUT_MS')
    idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='TARIFFICATION_SUBSCRIBERS_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    max_retry_count: int = Field(default=5, ge=0, alias='TARIFFICATION_SUBSCRIBERS_MAX_RETRY_COUNT')


class TarifficationOutboxSettings(BaseSettings):
    """Параметры работы Outbox для домена tariffication."""

    chunk_size: int = Field(default=50, ge=1, alias='TARIFFICATION_OUTBOX_CHUNK_SIZE')
    idle_timeout_ms: int = Field(default=1000, ge=0, alias='TARIFFICATION_OUTBOX_IDLE_TIMEOUT_MS')
    idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='TARIFFICATION_OUTBOX_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    failed_chunk_size: int = Field(default=50, ge=1, alias='TARIFFICATION_OUTBOX_FAILED_CHUNK_SIZE')
    failed_idle_timeout_ms: int = Field(default=1000, ge=0, alias='TARIFFICATION_OUTBOX_FAILED_IDLE_TIMEOUT_MS')
    failed_idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='TARIFFICATION_OUTBOX_FAILED_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    max_retries: int = Field(default=5, ge=0, alias='TARIFFICATION_OUTBOX_MAX_RETRIES')
