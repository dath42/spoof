from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class AdditionalTransportExpenseParentCreatedDomainEvent(DomainEvent):
    id: int
    name: str
    guid: UUID
    parent_id: int | None
    nested_depth: int
    created_at: datetime
    updated_at: datetime
