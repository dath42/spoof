from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class ProductGroupParentUpdatedDomainEvent(DomainEvent):
    id: int
    guid: UUID
    name: str | None
    parent_id: int | None
    updated_at: datetime
    nested_depth: int | None
