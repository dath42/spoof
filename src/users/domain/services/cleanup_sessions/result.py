from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult
from src.users.domain.events.session_cleaned_up import SessionCleanedUpDomainEvent


@dataclass(frozen=True)
class CleanupSessionsDomainResult(DomainResult):
    events: list[SessionCleanedUpDomainEvent]
