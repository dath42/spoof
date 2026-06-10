from __future__ import annotations

from collections.abc import Callable

import pytest

from src.tariffication.adapters.repositories.delivery_rates_repo import DeliveryRatesInMemoryRepo
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.argument import ExpireDeliveryRatesArgument
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.domain_event import (
    DeliveryRateExpiredDomainEvent,
)
from src.tariffication.domain.delivery_rate.services.expire_delivery_rates.service import (
    ExpireDeliveryRatesDomainService,
)


class TestExpireDeliveryRatesDomainService:
    @pytest.fixture(autouse=True)
    def setup(self, expire_delivery_rates_domain_service: ExpireDeliveryRatesDomainService):
        self.service = expire_delivery_rates_domain_service

    @pytest.mark.asyncio
    async def test_execute__expired_delivery_rates_exist__returns_domain_result_with_expired_events_and_message(
        self,
        expire_delivery_rates_domain_service_factory: Callable[..., ExpireDeliveryRatesDomainService],
        expire_delivery_rates_argument: ExpireDeliveryRatesArgument,
    ) -> None:
        # arrange
        service = expire_delivery_rates_domain_service_factory(expired_ids=[1, 2])
        argument = expire_delivery_rates_argument

        # act
        domain_result = await service.execute(argument)

        # assert
        assert service.repo.expire_calls == 1
        assert len(domain_result.events) == 2
        assert all(isinstance(event, DeliveryRateExpiredDomainEvent) for event in domain_result.events)
        assert {event.guid for event in domain_result.events} == {
            DeliveryRatesInMemoryRepo._entity_guid('delivery_rate', 1),
            DeliveryRatesInMemoryRepo._entity_guid('delivery_rate', 2),
        }
        assert domain_result.message == 'Истекли тарифы доставки ids=[1, 2]'

    @pytest.mark.asyncio
    async def test_execute__no_expired_delivery_rates__returns_domain_result_with_empty_events_and_message(
        self,
        expire_delivery_rates_argument: ExpireDeliveryRatesArgument,
    ) -> None:
        # arrange
        argument = expire_delivery_rates_argument

        # act
        domain_result = await self.service.execute(argument)

        # assert
        assert self.service.repo.expire_calls == 1
        assert domain_result.events == []
        assert domain_result.message == 'Нет истекших тарифов доставки'
