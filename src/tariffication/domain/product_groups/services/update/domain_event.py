from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.shared_kernel.domain.event import DomainEvent


@dataclass(frozen=True)
class ProductGroupUpdatedDomainEvent(DomainEvent):
    id: int
    name: str | None
    is_all_products_required: bool | None
    parent_id: int | None
    is_external: bool | None
    is_archived: bool | None
    guid: UUID | None
    updated_at: datetime
    nomenclature_ids: list[int]
