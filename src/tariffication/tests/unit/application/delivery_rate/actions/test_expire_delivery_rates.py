from __future__ import annotations

import uuid
from collections.abc import Callable

import pytest

from src.shared_kernel.adapters.context_vars import correlation_id_scope
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.action import ExpireDeliveryRatesAction
from src.tariffication.application.delivery_rate.actions.expire_delivery_rates.command import ExpireDeliveryRatesCommand


class TestExpireDeliveryRatesAction:
    @pytest.fixture(autouse=True)
    def setup(self, expire_delivery_rates_action: ExpireDeliveryRatesAction):
        self.action = expire_delivery_rates_action

    @pytest.mark.asyncio
    async def test_execute_command__expired_delivery_rates_exist__completes_successfully(
        self,
        expire_delivery_rates_command: ExpireDeliveryRatesCommand,
        expire_delivery_rates_action_factory: Callable[..., ExpireDeliveryRatesAction],
    ) -> None:
        # arrange
        action = expire_delivery_rates_action_factory(expired_ids=[1, 2])
        cmd = expire_delivery_rates_command

        # act
        with correlation_id_scope(uuid.uuid4()):
            await action.execute_command(cmd)

        # assert
        assert action.domain_service.repo.expire_calls == 1

    @pytest.mark.asyncio
    async def test_execute_command__no_expired_delivery_rates__completes_successfully(
        self,
        expire_delivery_rates_command: ExpireDeliveryRatesCommand,
    ) -> None:
        # arrange
        cmd = expire_delivery_rates_command

        # act
        with correlation_id_scope(uuid.uuid4()):
            await self.action.execute_command(cmd)

        # assert
        assert self.action.domain_service.repo.expire_calls == 1
