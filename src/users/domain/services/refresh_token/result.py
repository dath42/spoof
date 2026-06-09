from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.result import DomainResult
from src.users.domain.events.user_token_refreshed import UserTokenRefreshedDomainEvent


@dataclass(frozen=True)
class RefreshTokenDomainResultDTO:
    session_token: UUID
    expires_at: datetime


@dataclass(frozen=True)
class RefreshTokenDomainResult(DomainResult):
    events: list[UserTokenRefreshedDomainEvent]
    data: RefreshTokenDomainResultDTO
