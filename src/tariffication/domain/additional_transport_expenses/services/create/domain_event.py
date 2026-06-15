from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent
from src.tariffication.domain.enums import VehicleTypesEnum


@dataclass(frozen=True)
class AdditionalTransportExpenseCreatedDomainEvent(DomainEvent):
    id: int
    created_at: datetime
    updated_at: datetime
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool
    guid: UUID
    vehicle_type: VehicleTypesEnum
