from __future__ import annotations

import uuid

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.shared_kernel.application.abstract_action import AbstractCommandAction


class TestAbstractCommandActionOutboxSaveEvents:
    @pytest.mark.asyncio
    async def test_save_events__outside_correlation_id_scope__raises_value_error(
        self,
        outbox_command_action_with_memory_outbox: AbstractCommandAction,
        outbox_publisher_sample_kit,
    ) -> None:
        # arrange
        publisher = outbox_command_action_with_memory_outbox
        event = outbox_publisher_sample_kit.event_a(1)

        # act
        with pytest.raises(ValueError) as exc_info:
            await publisher.save_events([event])

        # assert
        assert 'Пустой correlation_id' in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_save_events__with_correlation_scope__persists_mapped_rows(
        self,
        outbox_command_action_with_memory_outbox: AbstractCommandAction,
        outbox_publisher_sample_kit,
        outbox_in_memory_repo,
    ) -> None:
        # arrange
        publisher = outbox_command_action_with_memory_outbox
        kit = outbox_publisher_sample_kit

        # act
        with correlation_id_scope(uuid.uuid4()):
            await publisher.save_events([kit.event_a(1), kit.event_b('x')])

        # assert
        async with outbox_in_memory_repo._lock:
            assert len(outbox_in_memory_repo._events) == 2

    @pytest.mark.asyncio
    async def test_save_events__empty_list__does_not_touch_repo(
        self,
        outbox_command_action_with_memory_outbox: AbstractCommandAction,
        outbox_in_memory_repo,
    ) -> None:
        # arrange
        publisher = outbox_command_action_with_memory_outbox

        # act
        await publisher.save_events([])

        # assert
        async with outbox_in_memory_repo._lock:
            assert len(outbox_in_memory_repo._events) == 0
