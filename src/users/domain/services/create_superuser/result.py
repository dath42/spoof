from dataclasses import dataclass

from src.shared_kernel.domain.result import DomainResult
from src.users.domain.events.user_created import UserCreatedDomainEvent


@dataclass(frozen=True)
class CreateSuperuserDomainResult(DomainResult):
    events: list[UserCreatedDomainEvent]
