from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class ProductGroupCreatedDomainEvent(DomainEvent):
    id: int
    name: str
    is_all_products_required: bool
    parent_id: int | None
    is_external: bool
    is_archived: bool
    guid: UUID
    created_at: datetime
    nomenclature_ids: tuple[int, ...]
