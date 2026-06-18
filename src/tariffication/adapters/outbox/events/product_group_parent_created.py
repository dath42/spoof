from dataclasses import asdict
from datetime import datetime
from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.product_groups.services.create_parent.domain_event import (
    ProductGroupParentCreatedDomainEvent,
)


class ProductGroupParentSchema(BaseSchema):
    id: int
    guid: UUID
    name: str
    parent_id: int | None
    created_at: datetime
    nested_depth: int


class ProductGroupParentCreatedOutboxEventSchema(OutboxEventSchema):
    data: ProductGroupParentSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: ProductGroupParentCreatedDomainEvent) -> Self:
        return cls(data=ProductGroupParentSchema(**asdict(event)))
