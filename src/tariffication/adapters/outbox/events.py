from __future__ import annotations

import datetime as dt
from dataclasses import asdict
from decimal import Decimal
from uuid import UUID

from src.shared_kernel.adapters.outbox.event_schema import OutboxEventSchema
from src.shared_kernel.adapters.schemas.base import BaseSchema
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.domain.enums import CurrencyEnum, VATEnum
from src.tariffication.domain.additional_transport_expenses.services.create.domain_event import (
    AdditionalTransportExpenseCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.change_status.domain_event import (
    DeliveryRateStatusChangedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.create_delivery_rate.domain_event import (
    DeliveryRateCreatedDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.domain_event import (
    DeliveryRateExpiredDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.update_delivery_rate.domain_event import (
    DeliveryRateUpdatedDomainEvent,
)
from src.tariffication.domain.enums import (
    DeliveryRulesEnum,
    StatusesEnum,
    TimeControlTypesEnum,
    TransportationTypesEnum,
    VehicleTypesEnum,
)
from src.tariffication.domain.user.services.create_user.domain_event import UserCreatedDomainEvent


class DirectionCostSchema(BaseSchema):
    region_guid: UUID | None
    railway_station_guid: UUID | None
    vehicle_type_guid: UUID
    product_group_guids: list[UUID]
    customer_delivery_cost: Decimal
    expeditor_delivery_cost: Decimal
    vat: VATEnum
    gross_weight: int
    search_time: Decimal
    delivery_time: Decimal


class DeliveryRateSchema(BaseSchema):
    guid: UUID
    status: StatusesEnum
    transportation_type: TransportationTypesEnum
    period_start_at: dt.datetime
    period_end_at: dt.datetime | None
    delivery_rule: DeliveryRulesEnum
    time_control_type: TimeControlTypesEnum
    currency: CurrencyEnum
    is_sum_with_vat: bool
    is_time_in_hours: bool
    comment: str | None
    responsible_person_guid: UUID
    region_guids: list[UUID]
    railway_station_guids: list[UUID]
    direction_costs: list[DirectionCostSchema]


class DeliveryRateCreatedOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: DeliveryRateCreatedDomainEvent) -> DeliveryRateCreatedOutboxEventSchema:
        return cls(data=DeliveryRateSchema(**asdict(event)))


class DeliveryRateUpdatedOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(cls, event: DeliveryRateUpdatedDomainEvent) -> DeliveryRateUpdatedOutboxEventSchema:
        return cls(data=DeliveryRateSchema(**asdict(event)))


class DeliveryRateStatusChangedSchema(BaseSchema):
    guid: UUID
    status: StatusesEnum


class DeliveryRateStatusChangedOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateStatusChangedSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: DeliveryRateStatusChangedDomainEvent,
    ) -> DeliveryRateStatusChangedOutboxEventSchema:
        return cls(data=DeliveryRateStatusChangedSchema(guid=event.guid, status=event.status))


class DeliveryRateExpiredSchema(BaseSchema):
    guid: UUID


class DeliveryRateExpiredOutboxEventSchema(OutboxEventSchema):
    data: DeliveryRateExpiredSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: DeliveryRateExpiredDomainEvent,
    ) -> DeliveryRateExpiredOutboxEventSchema:
        return cls(data=DeliveryRateExpiredSchema(guid=event.guid))


class UserCreatedSchema(BaseSchema):
    email: str
    responsible_person_guid: UUID


class UserCreatedOutboxEventSchema(OutboxEventSchema):
    data: UserCreatedSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: UserCreatedDomainEvent,
    ) -> UserCreatedOutboxEventSchema:
        return cls(data=UserCreatedSchema(email=event.email, responsible_person_guid=event.responsible_person_guid))


class AdditionalTransportExpenseSchema(BaseSchema):
    id: int
    created_at: dt.datetime
    updated_at: dt.datetime
    name: str
    parent_id: int | None
    nomenclature_id: int | None
    is_delivery_rate: bool | None
    is_external: bool
    is_archived: bool
    guid: UUID
    vehicle_type: VehicleTypesEnum


class AdditionalTransportExpenseCreatedOutboxEventSchema(OutboxEventSchema):
    data: AdditionalTransportExpenseSchema
    event_type: InboxOutboxEventTypesEnum = InboxOutboxEventTypesEnum.DOMAIN

    @classmethod
    def from_event(
        cls,
        event: AdditionalTransportExpenseCreatedDomainEvent,
    ) -> AdditionalTransportExpenseCreatedOutboxEventSchema:
        return cls(
            data=AdditionalTransportExpenseSchema(
                id=event.id,
                created_at=event.created_at,
                updated_at=event.updated_at,
                name=event.name,
                parent_id=event.parent_id,
                nomenclature_id=event.nomenclature_id,
                is_delivery_rate=event.is_delivery_rate,
                is_external=event.is_external,
                is_archived=event.is_archived,
                guid=event.guid,
                vehicle_type=event.vehicle_type,
            ),
        )
