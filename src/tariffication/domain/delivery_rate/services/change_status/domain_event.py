from dataclasses import dataclass
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent
from src.tariffication.domain.enums import StatusesEnum


@dataclass(frozen=True)
class DeliveryRateStatusChangedDomainEvent(DomainEvent):
    guid: UUID
    status: StatusesEnum
