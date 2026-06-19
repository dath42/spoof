from pydantic import Field

from src.shared_kernel.adapters.config.base import BaseSettings


class TarifficationInboxSettings(BaseSettings):
    """Параметры работы Inbox для домена tariffication."""

    prefetch_count: int = Field(default=1, ge=1, alias='TARIFFICATION_INBOX_PREFETCH_COUNT')
    chunk_size: int = Field(default=50, ge=1, alias='TARIFFICATION_INBOX_CHUNK_SIZE')
    idle_timeout_ms: int = Field(default=1000, ge=0, alias='TARIFFICATION_INBOX_IDLE_TIMEOUT_MS')
    idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='TARIFFICATION_INBOX_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    failed_chunk_size: int = Field(default=50, ge=1, alias='TARIFFICATION_INBOX_FAILED_CHUNK_SIZE')
    failed_idle_timeout_ms: int = Field(default=1000, ge=0, alias='TARIFFICATION_INBOX_FAILED_IDLE_TIMEOUT_MS')
    failed_idle_backoff_batch_threshold: int = Field(
        default=1,
        ge=1,
        alias='TARIFFICATION_INBOX_FAILED_IDLE_BACKOFF_BATCH_THRESHOLD',
    )
    max_retries: int = Field(default=5, ge=0, alias='TARIFFICATION_INBOX_MAX_RETRIES')
    max_processing_duration_min: int = Field(default=5, ge=0, alias='TARIFFICATION_INBOX_MAX_DURATION_MIN')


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


class TarifficationDictionariesSettings(BaseSettings):
    """Параметры работы со справочниками для домена tariffication."""

    max_nesting_depth: int = Field(default=3, ge=0, alias='DICTIONARIES_MAX_NESTING_DEPTH')
