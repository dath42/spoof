from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class DeliveryRateExpiredDomainEvent(DomainEvent):
    guid: UUID
