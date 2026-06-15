from __future__ import annotations

import datetime as dt
from typing import Any
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum


class OutboxEventBase(Base):
    __tablename__ = 'outbox_events'
    __abstract__ = True

    event_id: Mapped[UUID] = mapped_column(sa.UUID)
    status: Mapped[OutboxEventStatusesEnum] = mapped_column(
        sa.String(length=max(len(item.value) for item in OutboxEventStatusesEnum)),
        index=True,
    )
    event_type: Mapped[InboxOutboxEventTypesEnum] = mapped_column(
        sa.String(length=max(len(item.value) for item in InboxOutboxEventTypesEnum)),
    )
    event: Mapped[str] = mapped_column()
    source: Mapped[str] = mapped_column()
    event_version: Mapped[int | None] = mapped_column(sa.SmallInteger)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB)
    retry_count: Mapped[int | None] = mapped_column(sa.SmallInteger)
    last_error: Mapped[str | None] = mapped_column()
    last_failed_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True))
    published_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True))
    correlation_id: Mapped[UUID] = mapped_column(sa.UUID)
    trace_id: Mapped[UUID | None] = mapped_column(sa.UUID)

    @classmethod
    def get_table_args(cls, domain: str) -> tuple[sa.Index | dict[str, str], ...]:
        return (
            sa.Index(
                f'idx_{domain}_outbox_event_status_new',
                'status',
                'created_at',
                postgresql_where=(sa.column('status', sa.String) == OutboxEventStatusesEnum.NEW.value),
            ),
            sa.Index(
                f'idx_{domain}_outbox_event_status_failed',
                'status',
                'created_at',
                postgresql_where=(sa.column('status', sa.String) == OutboxEventStatusesEnum.FAILED.value),
            ),
            {'schema': domain},
        )
