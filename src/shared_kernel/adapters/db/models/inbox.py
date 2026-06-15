from __future__ import annotations

import datetime as dt
from typing import Any
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.shared_kernel.adapters.db.model_base import Base
from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum


class InboxEventBase(Base):
    __tablename__ = 'inbox_events'
    __abstract__ = True

    event_id: Mapped[UUID] = mapped_column(sa.UUID)
    status: Mapped[InboxEventStatusesEnum] = mapped_column(
        sa.String(length=max(len(item.value) for item in InboxEventStatusesEnum)),
        index=True,
    )
    event_type: Mapped[InboxOutboxEventTypesEnum] = mapped_column(
        sa.String(length=max(len(item.value) for item in InboxOutboxEventTypesEnum)),
    )
    event: Mapped[str] = mapped_column()
    source: Mapped[str] = mapped_column()
    action: Mapped[str] = mapped_column()
    event_version: Mapped[int | None] = mapped_column(sa.SmallInteger)
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB)
    retry_count: Mapped[int | None] = mapped_column(sa.SmallInteger)
    last_error: Mapped[str | None] = mapped_column()
    last_failed_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True))
    received_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True))
    processed_at: Mapped[dt.datetime | None] = mapped_column(sa.DateTime(timezone=True))
    correlation_id: Mapped[UUID] = mapped_column(sa.UUID)
    trace_id: Mapped[UUID | None] = mapped_column(sa.UUID)

    @staticmethod
    def get_table_args(domain: str) -> tuple[sa.Index | dict[str, str], ...]:
        return (
            sa.Index(
                f'idx_{domain}_inbox_event_status_received',
                'status',
                'action',
                'created_at',
                postgresql_where=(sa.column('status', sa.String) == InboxEventStatusesEnum.RECEIVED.value),
            ),
            sa.Index(
                f'idx_{domain}_inbox_event_status_failed',
                'status',
                'action',
                'created_at',
                postgresql_where=(sa.column('status', sa.String) == InboxEventStatusesEnum.FAILED.value),
            ),
            {'schema': domain},
        )
