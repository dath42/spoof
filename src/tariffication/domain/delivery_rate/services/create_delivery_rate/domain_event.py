from dataclasses import dataclass

from src.shared_kernel.domain.event import DomainEvent
from src.tariffication.domain.delivery_rate.common_events import DeliveryRateDomainEventDTO


@dataclass(frozen=True)
class DeliveryRateCreatedDomainEvent(DeliveryRateDomainEventDTO, DomainEvent):
    pass
