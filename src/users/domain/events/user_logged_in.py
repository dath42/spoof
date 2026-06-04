from dataclasses import dataclass

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class UserLoggedInDomainEvent(DomainEvent):
    email: str
    user_id: int
