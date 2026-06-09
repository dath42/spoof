from dataclasses import dataclass

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class UserLoggedOutDomainEvent(DomainEvent):
    session_id: int
    user_id: int
