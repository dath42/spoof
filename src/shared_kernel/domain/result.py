from dataclasses import dataclass

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class DomainResultDTO:
    pass


@dataclass(frozen=True)
class DomainResult:
    events: list[DomainEvent]
    data: DomainResultDTO | None = None
    message: str | None = None
