from dataclasses import asdict
from datetime import datetime
from typing import Self
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.tariffication.domain.product_groups.services.update.domain_event import ProductGroupUpdatedDomainEvent


class ProductGroupSchema(BaseSchema):
    id: int
    name: str | None
    is_all_products_required: bool | None
    parent_id: int | None
    is_external: bool | None
    is_archived: bool | None
    guid: UUID | None
    updated_at: datetime
    nomenclature_ids: list[int]


class ProductGroupUpdatedOutboxEventSchema(OutboxEventSchema):
    data: ProductGroupSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: ProductGroupUpdatedDomainEvent) -> Self:
        return cls(data=ProductGroupSchema(**asdict(event)))
