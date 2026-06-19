import datetime as dt
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from src.shared_kernel.application.enums import InboxEventStatusesEnum, InboxOutboxEventTypesEnum
from src.shared_kernel.domain.dto.repo_dto import RepoInput, RepoOutput


@dataclass(frozen=True)
class CreateInboxEventRepoInput(RepoInput):
    event_id: UUID
    name: str
    source: str
    action: str
    type: InboxOutboxEventTypesEnum
    received_at: dt.datetime
    version: int | None
    payload: dict[str, Any]
    correlation_id: UUID
    trace_id: UUID | None


@dataclass(frozen=True)
class UpdateInboxEventRepoInput(RepoInput):
    id: int
    status: InboxEventStatusesEnum
    retry_count: int
    last_error: str | None = None
    last_failed_at: dt.datetime | None = None
    processed_at: dt.datetime | None = None


@dataclass(frozen=True)
class InboxEventRepoDTO:
    id: int
    type: InboxOutboxEventTypesEnum
    status: InboxEventStatusesEnum
    uuid: UUID
    name: str
    source: str
    version: int | None
    payload: dict[str, Any]
    action: str
    received_at: dt.datetime | None
    correlation_id: UUID
    trace_id: UUID | None
    last_error: str | None = None
    retry_count: int | None = None
    last_failed_at: dt.datetime | None = None
    processed_at: dt.datetime | None = None


@dataclass(frozen=True)
class GetInboxEventsRepoOutput(RepoOutput):
    total_count: int
    events: list[InboxEventRepoDTO]


@dataclass(frozen=True)
class GetProcessingInboxEventsRepoOutput(RepoOutput):
    id: int
    retry_count: int | None
