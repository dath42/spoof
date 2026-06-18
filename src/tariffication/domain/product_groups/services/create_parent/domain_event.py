from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class ProductGroupParentCreatedDomainEvent(DomainEvent):
    id: int
    guid: UUID
    name: str
    parent_id: int | None
    created_at: datetime
    nested_depth: int
