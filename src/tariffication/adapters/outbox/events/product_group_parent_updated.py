from dataclasses import asdict
from datetime import datetime
from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.product_groups.services.update_parent.domain_event import (
    ProductGroupParentUpdatedDomainEvent,
)


class ProductGroupParentSchema(BaseSchema):
    id: int
    guid: UUID
    name: str
    parent_id: int | None
    updated_at: datetime
    nested_depth: int | None


class ProductGroupParentUpdatedOutboxEventSchema(OutboxEventSchema):
    data: ProductGroupParentSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: ProductGroupParentUpdatedDomainEvent) -> Self:
        return cls(data=ProductGroupParentSchema(**asdict(event)))
