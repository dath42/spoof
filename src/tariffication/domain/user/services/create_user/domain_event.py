from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class UserCreatedDomainEvent(DomainEvent):
    email: str
    responsible_person_guid: UUID
