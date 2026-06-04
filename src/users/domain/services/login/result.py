from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.result import DomainResult
from src.users.domain.events.user_logged_in import UserLoggedInDomainEvent


@dataclass(frozen=True)
class LoginDomainResultDTO:
    session_token: UUID
    expires_at: datetime


@dataclass(frozen=True)
class LoginDomainResult(DomainResult):
    events: list[UserLoggedInDomainEvent]
    data: LoginDomainResultDTO
