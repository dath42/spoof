from dataclasses import asdict
from datetime import datetime
from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.product_groups.services.create.domain_event import ProductGroupCreatedDomainEvent


class ProductGroupSchema(BaseSchema):
    id: int
    name: str
    is_all_products_required: bool
    parent_id: int | None
    is_external: bool
    is_archived: bool
    guid: UUID
    created_at: datetime
    nomenclature_ids: tuple[int, ...]


class ProductGroupCreatedOutboxEventSchema(OutboxEventSchema):
    data: ProductGroupSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: ProductGroupCreatedDomainEvent) -> Self:
        return cls(data=ProductGroupSchema(**asdict(event)))
