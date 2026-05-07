import datetime as dt
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum, OutboxEventStatusesEnum
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class OutboxEventRepoOutputDTO:
    id: int
    uuid: UUID
    status: OutboxEventStatusesEnum
    type: InboxOutboxEventTypesEnum
    name: str
    source: str
    version: int | None
    payload: dict[str, Any]
    correlation_id: UUID
    trace_id: UUID | None
    retry_count: int | None
    last_error: str | None
    published_at: dt.datetime | None
    last_failed_at: dt.datetime | None


@dataclass(frozen=True)
class GetOutboxEventsRepoOutput(RepoOutput):
    total_count: int
    events: list[OutboxEventRepoOutputDTO]


@dataclass(frozen=True)
class UpdateOutboxEventRepoInput(RepoInput):
    id: int
    status: OutboxEventStatusesEnum
    retry_count: int | None = None
    last_error: str | None = None
    published_at: dt.datetime | None = None
    last_failed_at: dt.datetime | None = None
