from dataclasses import dataclass

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class SessionCleanedUpDomainEvent(DomainEvent):
    session_id: int
