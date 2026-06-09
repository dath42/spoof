from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult
from src.users.domain.events.user_logged_out import UserLoggedOutDomainEvent


@dataclass(frozen=True)
class LogoutDomainResultDTO:
    session_id: int


@dataclass(frozen=True)
class LogoutDomainResult(DomainResult):
    events: list[UserLoggedOutDomainEvent]
    data: LogoutDomainResultDTO
