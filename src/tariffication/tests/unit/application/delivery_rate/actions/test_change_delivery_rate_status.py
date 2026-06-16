from __future__ import annotations

import uuid
from collections.abc import Callable

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.adapters.outbox.outbox import InMemoryOutbox
from src.shared_kernel.application.enums import InboxOutboxEventTypesEnum
from src.shared_kernel.domain.exceptions import NotFoundException
from src.tariffication.adapters.outbox.events.delivery_rate_status_changed import (
    DeliveryRateStatusChangedOutboxEventSchema,
)
from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.action import (
    ChangeDeliveryRateStatusAction,
)
from src.tariffication.application.delivery_rate.actions.change_delivery_rate_status.command import (
    ChangeDeliveryRateStatusCommand,
)
from src.tariffication.domain.delivery_rate.services.change_status.domain_event import (
    DeliveryRateStatusChangedDomainEvent,
)


class TestChangeDeliveryRateStatusAction:
    @pytest.fixture(autouse=True)
    def setup(self, change_delivery_rate_status_action: ChangeDeliveryRateStatusAction):
        self.action = change_delivery_rate_status_action

    @pytest.mark.asyncio
    async def test_execute_command__valid_command__persists_repo_and_saves_outbox_event(
        self,
        change_delivery_rate_status_command: ChangeDeliveryRateStatusCommand,
        delivery_rates_in_memory_repo_with_existing_delivery_rate: DeliveryRatesInMemoryRepo,
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        cmd = change_delivery_rate_status_command
        repo_output = delivery_rates_in_memory_repo_with_existing_delivery_rate._stored_outputs[cmd.id]

        # act
        with correlation_id_scope(uuid.uuid4()):
            await self.action.execute_command(cmd)

        # assert
        assert len(delivery_rates_in_memory_repo_with_existing_delivery_rate.changed_status_objects) == 1
        repo_dto = next(
            iter(delivery_rates_in_memory_repo_with_existing_delivery_rate.changed_status_objects[-1].values()),
        )
        assert repo_dto.id == cmd.id
        assert repo_dto.status == cmd.status

        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 1
            outbox_event = next(iter(in_memory_outbox._events.values()))

        assert outbox_event.name == 'delivery_rate_status_changed'
        assert outbox_event.type == InboxOutboxEventTypesEnum.DOMAIN
        domain_event = DeliveryRateStatusChangedDomainEvent(guid=repo_output.guid, status=cmd.status)
        assert outbox_event.payload == DeliveryRateStatusChangedOutboxEventSchema.from_event(
            domain_event,
        ).data.model_dump(serialize_as_any=True)

    @pytest.mark.asyncio
    async def test_execute_command__delivery_rate_not_exist__raises_not_found_exception(
        self,
        change_delivery_rate_status_command_factory: Callable[..., ChangeDeliveryRateStatusCommand],
        change_delivery_rate_status_action_factory: Callable[..., ChangeDeliveryRateStatusAction],
        in_memory_outbox: InMemoryOutbox,
    ) -> None:
        # arrange
        action = change_delivery_rate_status_action_factory(is_exists=False)
        cmd = change_delivery_rate_status_command_factory(id=1)

        # act
        with pytest.raises(NotFoundException) as exc_info:
            await action.execute_command(cmd)

        # assert
        assert str(exc_info.value) == 'Тариф доставки не найден.'
        assert exc_info.value.code == 'DELIVERY_RATE_EXISTS'
        assert len(action.domain_service.repo.changed_status_objects) == 0
        async with in_memory_outbox._lock:
            assert len(in_memory_outbox._events) == 0
